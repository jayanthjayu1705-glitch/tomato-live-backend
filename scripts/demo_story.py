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


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def send_signed_webhook(
    client: httpx.Client, secret: str, payload: dict
) -> httpx.Response:
    raw_body = json.dumps(payload).encode("utf-8")
    ts = int(time.time())
    signed = f"{ts}.".encode("utf-8") + raw_body
    sig = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return client.post(
        "/api/payments/webhook",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Signature": f"t={ts},v1={sig}",
        },
    )


def main():
    secret = load_webhook_secret()
    run_id = str(int(time.time()))

    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        print("\n=== 1. Health Check ===")
        r = client.get("/health")
        print(f"[{r.status_code}] {r.json()}")
        if r.status_code != 200:
            print("Server health check failed. Stop here and check Terminal 1.")
            return

        print("\n=== 2. Create Actors (2 riders, 1 restaurant, 1 customer) ===")
        r = client.post(
            "/api/eval/actors",
            json={
                "riders": 2,
                "restaurants": 1,
                "customers": 1,
                "near": {"lat": 12.9716, "lng": 77.5946},
                "rider_capacity": 2,
            },
        )
        r.raise_for_status()
        actors = r.json()
        rider_close = actors["riders"][0]
        rider_far = actors["riders"][1]
        restaurant = actors["restaurants"][0]
        customer = actors["customers"][0]
        print(f"Customer:    {customer['id']}")
        print(f"Restaurant:  {restaurant['id']}")
        print(f"Close Rider: {rider_close['id']}")
        print(f"Far Rider:   {rider_far['id']}")

        print("\n=== 3. Place Order + Double-Click Duplicate Check ===")
        idem_key = f"demo-order-{run_id}"
        order_body = {
            "restaurant_id": restaurant["id"],
            "items": [{"name": "Masala Dosa", "qty": 2, "price": 120}],
            "total": 240,
            "pickup_lat": 12.9716,
            "pickup_lng": 77.5946,
            "delivery_lat": 12.9816,
            "delivery_lng": 77.6046,
        }
        headers = {**auth_header(customer["token"]), "Idempotency-Key": idem_key}
        r1 = client.post("/api/orders", json=order_body, headers=headers)
        r2 = client.post("/api/orders", json=order_body, headers=headers)
        if r1.status_code != 201:
            print(f"Order failed [{r1.status_code}]: {r1.text}")
            return
        order_id = r1.json()["id"]
        print(
            f"First tap  [{r1.status_code}] -> id={order_id}, status={r1.json()['status']}"
        )
        print(
            f"Second tap [{r2.status_code}] -> id={r2.json()['id']} "
            f"(same order? {order_id == r2.json()['id']})"
        )

        print("\n=== 4. Try Accepting BEFORE Payment (Should Return 409) ===")
        r = client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "ACCEPTED"},
            headers=auth_header(restaurant["token"]),
        )
        print(f"[{r.status_code}] {r.json()}")

        print("\n=== 5. Send Signed Payment Webhook + Replay Check ===")
        evt_payload = {
            "id": f"evt_demo_{run_id}",
            "type": "payment.succeeded",
            "data": {"order_id": order_id, "amount": 240},
        }
        p1 = send_signed_webhook(client, secret, evt_payload)
        p2 = send_signed_webhook(client, secret, evt_payload)
        print(f"First webhook  [{p1.status_code}] -> {p1.json()}")
        print(f"Replay webhook [{p2.status_code}] -> {p2.json()}")

        print("\n=== 6. Turn Both Riders Online via GPS Pings ===")
        client.post(
            f"/api/riders/{rider_close['id']}/location",
            json={"lat": 12.9716, "lng": 77.5946},
            headers=auth_header(rider_close["token"]),
        )
        client.post(
            f"/api/riders/{rider_far['id']}/location",
            json={"lat": 13.0200, "lng": 77.6500},
            headers=auth_header(rider_far["token"]),
        )
        print(f"Close rider ({rider_close['id']}) pinged near pickup.")
        print(f"Far rider   ({rider_far['id']}) pinged ~8 km away.")

        print("\n=== 7. Restaurant Marks Order READY ===")
        r = client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "READY"},
            headers=auth_header(restaurant["token"]),
        )
        print(f"[{r.status_code}] status={r.json().get('status')}")

        print("\n=== 8. Wait for Worker to Offer Order to Nearest Rider ===")
        offer = None
        for attempt in range(1, 16):
            time.sleep(1)
            res = client.get(
                f"/api/riders/{rider_close['id']}/offers",
                headers=auth_header(rider_close["token"]),
            )
            offers = res.json().get("offers", [])
            if offers:
                offer = offers[0]
                print(f"Offer arrived in ~{attempt}s! offer_id={offer['offer_id']}")
                break
            print(f"  checking... ({attempt}s)")

        far_offers = (
            client.get(
                f"/api/riders/{rider_far['id']}/offers",
                headers=auth_header(rider_far["token"]),
            )
            .json()
            .get("offers", [])
        )
        print(f"Far rider offer count: {len(far_offers)} (expected: 0)")

        if not offer:
            print("No offer arrived yet. Check Terminal 1 for any red errors.")
            return

        print("\n=== 9. Close Rider Accepts the Offer ===")
        r = client.post(
            f"/api/riders/{rider_close['id']}/offers/{offer['offer_id']}/accept",
            headers=auth_header(rider_close["token"]),
        )
        print(f"[{r.status_code}] {r.json()}")

        print("\n=== 10. Customer Asks AI Support: 'Where is my order?' ===")
        r = client.post(
            f"/api/orders/{order_id}/support",
            json={"message": "Where is my order and what is the ETA?"},
            headers=auth_header(customer["token"]),
        )
        sup = r.json()
        print(
            f"[{r.status_code}] provider={sup.get('ai_provider')} | "
            f"reason={sup.get('delay_reason')}"
        )
        print(f"Reply: {sup.get('reply')}")

        print("\n=== 11. Rider Picks Up + Moves + Live Tracking & SSE ===")
        client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "PICKED_UP"},
            headers=auth_header(rider_close["token"]),
        )
        client.post(
            f"/api/riders/{rider_close['id']}/location",
            json={"lat": 12.9766, "lng": 77.5996},
            headers=auth_header(rider_close["token"]),
        )
        snap = client.get(
            f"/api/orders/{order_id}/tracking",
            headers=auth_header(customer["token"]),
        ).json()
        print(
            f"Tracking -> status={snap['status']}, heading_to={snap['heading_to']}, "
            f"distance_km={snap['distance_km']}, eta_minutes={snap['eta_minutes']}, "
            f"rider_online={snap['rider_online']}"
        )

        try:
            with client.stream(
                "GET",
                f"/api/orders/{order_id}/stream",
                headers=auth_header(customer["token"]),
                timeout=10.0,
            ) as stream:
                lines = []
                for line in stream.iter_lines():
                    if line:
                        lines.append(line)
                    if len(lines) >= 2:
                        break
                if len(lines) >= 2:
                    print(f"SSE peek -> {lines[0]} | {lines[1][:90]}...")
                else:
                    print(f"SSE peek -> {lines}")
        except Exception as exc:
            print(f"SSE peek skipped: {exc}")

        print("\n=== 12. Rider Marks Order DELIVERED ===")
        client.post(
            f"/api/orders/{order_id}/status",
            json={"status": "DELIVERED"},
            headers=auth_header(rider_close["token"]),
        )
        final_snap = client.get(
            f"/api/orders/{order_id}/tracking",
            headers=auth_header(customer["token"]),
        ).json()
        print(
            f"Final -> status={final_snap['status']}, "
            f"eta_minutes={final_snap['eta_minutes']}"
        )
        print("\n=== COMPLETE! Every step finished. ===\n")


if __name__ == "__main__":
    main()