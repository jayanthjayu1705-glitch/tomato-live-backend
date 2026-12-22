import concurrent.futures
import hashlib
import hmac
import json
import time
from pathlib import Path
import httpx

BASE_URL = "http://127.0.0.1:8000"


def load_webhook_secret() -> str:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("WEBHOOK_SECRET="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return "whsec_aiopen_r2_test"


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def sign_bytes(secret: str, ts: int, raw_body: bytes) -> str:
    signed = f"{ts}.".encode("utf-8") + raw_body
    sig = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return f"t={ts},v1={sig}"


def send_webhook(
    client: httpx.Client,
    secret: str,
    payload: dict,
    ts: int | None = None,
    signature_override: str | None = None,
    tamper_body: bool = False,
) -> httpx.Response:
    raw_body = json.dumps(payload).encode("utf-8")
    use_ts = int(time.time()) if ts is None else ts
    sig_header = (
        signature_override
        if signature_override is not None
        else sign_bytes(secret, use_ts, raw_body)
    )
    body_to_send = raw_body + b" " if tamper_body else raw_body
    headers = {"Content-Type": "application/json"}
    if sig_header != "":
        headers["X-Signature"] = sig_header
    return client.post("/api/payments/webhook", content=body_to_send, headers=headers)


def create_paid_order(
    client: httpx.Client,
    secret: str,
    customer_token: str,
    restaurant_id: str,
    lat: float,
    lng: float,
    tag: str,
    total: float = 200.0,
) -> str:
    r = client.post(
        "/api/orders",
        json={
            "restaurant_id": restaurant_id,
            "items": [{"name": "Idli Vada", "qty": 2, "price": total / 2}],
            "total": total,
            "pickup_lat": lat,
            "pickup_lng": lng,
            "delivery_lat": lat + 0.01,
            "delivery_lng": lng + 0.01,
        },
        headers={**auth(customer_token), "Idempotency-Key": f"idem-{tag}"},
    )
    assert r.status_code == 201, r.text
    order_id = r.json()["id"]

    pay = send_webhook(
        client,
        secret,
        {
            "id": f"evt-{tag}",
            "type": "payment.succeeded",
            "data": {"order_id": order_id, "amount": total},
        },
    )
    assert pay.status_code == 200, pay.text
    assert pay.json()["order_status"] == "ACCEPTED"
    return order_id


def wait_for_offer(
    client: httpx.Client, rider_id: str, rider_token: str, order_id: str, timeout_s: int = 20
) -> dict | None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        res = client.get(f"/api/riders/{rider_id}/offers", headers=auth(rider_token))
        assert res.status_code == 200, res.text
        for offer in res.json().get("offers", []):
            if offer["order_id"] == order_id:
                return offer
        time.sleep(1)
    return None


def test_auth_and_error_format():
    print("\n[Test 1] Checking missing token (401) and consistent error JSON...")
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        r = client.get("/api/orders")
        assert r.status_code == 401
        body = r.json()
        assert "error" in body and body["error"]["code"] == 401

        actors = client.post(
            "/api/eval/actors",
            json={"riders": 0, "restaurants": 1, "customers": 2},
        ).json()
        c1, c2 = actors["customers"][0], actors["customers"][1]
        rest = actors["restaurants"][0]

        ord_res = client.post(
            "/api/orders",
            json={
                "restaurant_id": rest["id"],
                "items": [{"name": "Coffee", "qty": 1, "price": 50}],
                "total": 50,
            },
            headers={**auth(c1["token"]), "Idempotency-Key": f"auth-{time.time_ns()}"},
        )
        assert ord_res.status_code == 201
        order_id = ord_res.json()["id"]

        # Another customer must not read c1's order
        peek = client.get(f"/api/orders/{order_id}", headers=auth(c2["token"]))
        assert peek.status_code == 403
        print("  PASS: Unauthorized access blocked cleanly.")


def test_idempotency_and_state_machine():
    print("\n[Test 2] Checking idempotency shield and illegal status jumps...")
    tag = str(time.time_ns())
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        actors = client.post(
            "/api/eval/actors",
            json={"riders": 0, "restaurants": 1, "customers": 2},
        ).json()
        c1, c2 = actors["customers"][0], actors["customers"][1]
        rest = actors["restaurants"][0]

        idem_key = f"dup-{tag}"
        payload = {
            "restaurant_id": rest["id"],
            "items": [{"name": "Puri", "qty": 1, "price": 90}],
            "total": 90,
        }
        r1 = client.post("/api/orders", json=payload, headers={**auth(c1["token"]), "Idempotency-Key": idem_key})
        r2 = client.post("/api/orders", json=payload, headers={**auth(c1["token"]), "Idempotency-Key": idem_key})
        assert r1.status_code == 201 and r2.status_code == 201
        assert r1.json()["id"] == r2.json()["id"]
        order_id = r1.json()["id"]

        # Different customer reusing the exact same Idempotency-Key -> 409
        r_other = client.post("/api/orders", json=payload, headers={**auth(c2["token"]), "Idempotency-Key": idem_key})
        assert r_other.status_code == 409

        # Skipping straight PLACED -> READY -> 409
        skip = client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "READY"},
            headers=auth(rest["token"]),
        )
        assert skip.status_code == 409

        # Accepting before payment -> 409
        unpaid = client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "ACCEPTED"},
            headers=auth(rest["token"]),
        )
        assert unpaid.status_code == 409

        # Customer trying to mark READY -> 403
        bad_role = client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "READY"},
            headers=auth(c1["token"]),
        )
        assert bad_role.status_code == 403
        print("  PASS: Duplicate keys and illegal transitions blocked.")


def test_hmac_webhook_security():
    print("\n[Test 3] Checking fake, expired, tampered, and wrong-amount webhooks...")
    secret = load_webhook_secret()
    tag = str(time.time_ns())
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        actors = client.post(
            "/api/eval/actors",
            json={"riders": 0, "restaurants": 1, "customers": 1},
        ).json()
        cus, rest = actors["customers"][0], actors["restaurants"][0]
        order_id = client.post(
            "/api/orders",
            json={
                "restaurant_id": rest["id"],
                "items": [{"name": "Biryani", "qty": 1, "price": 240}],
                "total": 240,
            },
            headers={**auth(cus["token"]), "Idempotency-Key": f"pay-{tag}"},
        ).json()["id"]

        evt = {
            "id": f"evt-sec-{tag}",
            "type": "payment.succeeded",
            "data": {"order_id": order_id, "amount": 240},
        }

        # Missing header -> 401
        assert send_webhook(client, secret, evt, signature_override="").status_code == 401
        # Wrong secret -> 401
        assert send_webhook(client, "wrong_secret", evt).status_code == 401
        # Expired timestamp (10 minutes ago) -> 401
        assert send_webhook(client, secret, evt, ts=int(time.time()) - 600).status_code == 401
        # Tampered raw bytes -> 401
        assert send_webhook(client, secret, evt, tamper_body=True).status_code == 401
        # Wrong payment amount -> 400
        bad_amt = {
            "id": f"evt-badamt-{tag}",
            "type": "payment.succeeded",
            "data": {"order_id": order_id, "amount": 100},
        }
        assert send_webhook(client, secret, bad_amt).status_code == 400

        # Real webhook succeeds, replay is safely ignored
        ok1 = send_webhook(client, secret, evt)
        assert ok1.status_code == 200 and ok1.json()["duplicate"] is False
        ok2 = send_webhook(client, secret, evt)
        assert ok2.status_code == 200 and ok2.json()["duplicate"] is True
        print("  PASS: All fake/tampered/expired webhooks rejected.")


def test_parallel_accept_race_condition():
    print("\n[Test 4] Firing 5 parallel accepts on the same offer at once...")
    secret = load_webhook_secret()
    tag = str(time.time_ns())
    # Separate city coordinates so old riders never interfere
    lat, lng = 15.0, 75.0
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        actors = client.post(
            "/api/eval/actors",
            json={"riders": 1, "restaurants": 1, "customers": 1, "near": {"lat": lat, "lng": lng}, "rider_capacity": 2},
        ).json()
        rider = actors["riders"][0]
        rest = actors["restaurants"][0]
        cus = actors["customers"][0]

        client.post(f"/api/riders/{rider['id']}/location", json={"lat": lat, "lng": lng}, headers=auth(rider["token"]))
        order_id = create_paid_order(client, secret, cus["token"], rest["id"], lat, lng, f"race-{tag}")
        client.post(f"/api/orders/{order_id}/status", json={"status": "READY"}, headers=auth(rest["token"]))

        offer = wait_for_offer(client, rider["id"], rider["token"], order_id)
        assert offer is not None, "Expected dispatch worker to create an offer"

        def fire_accept(_idx: int) -> int:
            with httpx.Client(base_url=BASE_URL, timeout=30.0) as thread_client:
                resp = thread_client.post(
                    f"/api/riders/{rider['id']}/offers/{offer['offer_id']}/accept",
                    headers=auth(rider["token"]),
                )
                return resp.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
            codes = list(pool.map(fire_accept, range(5)))

        print(f"  Parallel HTTP codes: {codes}")
        assert codes.count(200) == 1, f"Expected strictly one 200, got {codes}"
        assert codes.count(409) == 4, f"Expected four 409 conflicts, got {codes}"
        print("  PASS: Row lock prevented double assignment.")


def test_rider_capacity_limit():
    print("\n[Test 5] Checking rider with capacity=1 holds only 1 order at a time...")
    secret = load_webhook_secret()
    tag = str(time.time_ns())
    lat, lng = 16.0, 74.0
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        actors = client.post(
            "/api/eval/actors",
            json={"riders": 1, "restaurants": 1, "customers": 1, "near": {"lat": lat, "lng": lng}, "rider_capacity": 1},
        ).json()
        rider = actors["riders"][0]
        rest = actors["restaurants"][0]
        cus = actors["customers"][0]

        client.post(f"/api/riders/{rider['id']}/location", json={"lat": lat, "lng": lng}, headers=auth(rider["token"]))
        o1 = create_paid_order(client, secret, cus["token"], rest["id"], lat, lng, f"cap1-{tag}")
        o2 = create_paid_order(client, secret, cus["token"], rest["id"], lat, lng, f"cap2-{tag}")

        client.post(f"/api/orders/{o1}/status", json={"status": "READY"}, headers=auth(rest["token"]))
        offer1 = wait_for_offer(client, rider["id"], rider["token"], o1)
        assert offer1 is not None, "Expected offer for Order 1"

        client.post(f"/api/orders/{o2}/status", json={"status": "READY"}, headers=auth(rest["token"]))
        # Accept Order 1 and confirm Order 2 does NOT pile onto this full rider
        acc = client.post(
            f"/api/riders/{rider['id']}/offers/{offer1['offer_id']}/accept",
            headers=auth(rider["token"]),
        )
        assert acc.status_code == 200
        time.sleep(4)
        offers_while_full = client.get(f"/api/riders/{rider['id']}/offers", headers=auth(rider["token"])).json()["offers"]
        assert all(o["order_id"] != o2 for o in offers_while_full), "Full rider should not get Order 2 yet"

        # Deliver Order 1 -> rider becomes free -> Order 2 should arrive
        client.post(f"/api/orders/{o1}/status", json={"status": "PICKED_UP"}, headers=auth(rider["token"]))
        client.post(f"/api/orders/{o1}/status", json={"status": "DELIVERED"}, headers=auth(rider["token"]))

        offer2 = wait_for_offer(client, rider["id"], rider["token"], o2, timeout_s=20)
        assert offer2 is not None, "Expected Order 2 to be offered once rider finished Order 1"
        print("  PASS: Capacity limit held at 1 and freed up after delivery.")


def test_offer_expires_and_jumps_to_next_rider():
    print("\n[Test 6] Testing 30-second offer expiry (this takes ~35-45 seconds)...")
    secret = load_webhook_secret()
    tag = str(time.time_ns())
    lat, lng = 17.0, 76.0
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        actors = client.post(
            "/api/eval/actors",
            json={"riders": 2, "restaurants": 1, "customers": 1, "near": {"lat": lat, "lng": lng}, "rider_capacity": 2},
        ).json()
        rider1, rider2 = actors["riders"][0], actors["riders"][1]
        rest = actors["restaurants"][0]
        cus = actors["customers"][0]

        # Rider 1 is at pickup; Rider 2 is ~1.5 km away
        client.post(f"/api/riders/{rider1['id']}/location", json={"lat": lat, "lng": lng}, headers=auth(rider1["token"]))
        client.post(f"/api/riders/{rider2['id']}/location", json={"lat": lat + 0.01, "lng": lng + 0.01}, headers=auth(rider2["token"]))

        order_id = create_paid_order(client, secret, cus["token"], rest["id"], lat, lng, f"exp-{tag}")
        client.post(f"/api/orders/{order_id}/status", json={"status": "READY"}, headers=auth(rest["token"]))

        offer1 = wait_for_offer(client, rider1["id"], rider1["token"], order_id)
        assert offer1 is not None, "Expected Rider 1 to get the first offer"
        print(f"  Rider 1 got {offer1['offer_id']}. Ignoring it for 30s...")

        # Keep Rider 2 online while letting Rider 1's offer expire silently
        offer2 = None
        start = time.time()
        while time.time() - start < 55:
            time.sleep(3)
            client.post(f"/api/riders/{rider2['id']}/location", json={"lat": lat + 0.01, "lng": lng + 0.01}, headers=auth(rider2["token"]))
            r2_offers = client.get(f"/api/riders/{rider2['id']}/offers", headers=auth(rider2["token"])).json()["offers"]
            found = [o for o in r2_offers if o["order_id"] == order_id]
            if found:
                offer2 = found[0]
                print(f"  Order jumped to Rider 2 after ~{int(time.time() - start)}s!")
                break

        assert offer2 is not None, "Expected expired offer to jump to Rider 2"

        # Rider 1 trying to accept the old expired offer must get 409
        late = client.post(
            f"/api/riders/{rider1['id']}/offers/{offer1['offer_id']}/accept",
            headers=auth(rider1["token"]),
        )
        assert late.status_code == 409
        print("  PASS: Expired offer moved to Rider 2 and late accept was blocked.")


def test_support_access_and_unassigned_eta():
    print("\n[Test 7] Checking AI support access control and null ETA fact...")
    secret = load_webhook_secret()
    tag = str(time.time_ns())
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        actors = client.post(
            "/api/eval/actors",
            json={"riders": 0, "restaurants": 1, "customers": 2},
        ).json()
        c1, c2 = actors["customers"][0], actors["customers"][1]
        rest = actors["restaurants"][0]
        order_id = create_paid_order(client, secret, c1["token"], rest["id"], 14.0, 78.0, f"sup-{tag}")

        # Wrong customer cannot open c1's support chat
        wrong = client.post(
            f"/api/orders/{order_id}/support",
            json={"message": "Where is it?"},
            headers=auth(c2["token"]),
        )
        assert wrong.status_code == 403

        sup = client.post(
            f"/api/orders/{order_id}/support",
            json={"message": "What is my ETA right now?"},
            headers=auth(c1["token"]),
        )
        assert sup.status_code == 200
        data = sup.json()
        assert data["delay_reason"] == "PREPARING_ON_TIME"
        assert data["facts_used"]["eta_minutes"] is None
        assert len(data["reply"]) > 5
        print(f"  PASS: provider={data['ai_provider']} | reply={data['reply']}")