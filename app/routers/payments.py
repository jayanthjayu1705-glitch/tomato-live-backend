import hashlib
import hmac
import json
import time
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import require_roles
from app.config import settings
from app.database import get_db
from app.models import Order, OrderStatusHistory, PaymentEvent, utc_now
from app.routers.orders import publish_order_event

router = APIRouter(prefix="/api/payments", tags=["Payments"])

REPLAY_WINDOW_SECONDS = 300  # 5 minutes


def _parse_signature_header(header_value: str) -> tuple[int, str]:
    """Parses 't=<unix>,v1=<hex>' safely."""
    parts = {}
    for piece in header_value.split(","):
        if "=" in piece:
            k, v = piece.strip().split("=", 1)
            parts[k.strip()] = v.strip()

    raw_t = parts.get("t")
    v1 = parts.get("v1")
    if not raw_t or not v1 or not raw_t.isdigit():
        raise HTTPException(status_code=401, detail="Malformed X-Signature header")

    return int(raw_t), v1


@router.post("/webhook")
async def payment_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    sig_header = request.headers.get("X-Signature")
    if not sig_header:
        raise HTTPException(status_code=401, detail="Missing X-Signature header")

    # 1. Read EXACT raw bytes (never re-encode JSON or the hash won't match!)
    raw_body = await request.body()
    timestamp, provided_sig = _parse_signature_header(sig_header)

    # 2. Block old replayed messages (older than 5 minutes)
    if abs(int(time.time()) - timestamp) > REPLAY_WINDOW_SECONDS:
        raise HTTPException(status_code=401, detail="Webhook signature timestamp expired")

    # 3. Verify HMAC-SHA256(secret, "<t>.<raw body>")
    signed_payload = f"{timestamp}.".encode("utf-8") + raw_body
    expected_sig = hmac.new(
        settings.WEBHOOK_SECRET.encode("utf-8"),
        signed_payload,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected_sig, provided_sig):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    # 4. Parse and validate webhook body
    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    event_id = payload.get("id")
    event_type = payload.get("type")
    data = payload.get("data") or {}
    order_id = data.get("order_id")
    amount = data.get("amount")

    if not event_id or not event_type or not order_id or amount is None:
        raise HTTPException(
            status_code=422,
            detail="Webhook must contain id, type, data.order_id, and data.amount",
        )

    try:
        amount_val = float(amount)
    except (ValueError, TypeError):
        raise HTTPException(status_code=422, detail="Payment amount must be a number")

    if amount_val < 0:
        raise HTTPException(status_code=422, detail="Payment amount cannot be negative")

    # 5. Lock the order row so parallel webhooks cannot double-process it
    order_res = await db.execute(
        select(Order).where(Order.id == order_id).with_for_update()
    )
    order = order_res.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # 6. Idempotency check: if this webhook event ID was already saved, ignore safely
    existing_evt = await db.execute(
        select(PaymentEvent).where(PaymentEvent.id == event_id)
    )
    if existing_evt.scalar_one_or_none():
        return {
            "received": True,
            "duplicate": True,
            "status": "already_processed",
            "order_id": order.id,
        }

    if event_type == "payment.succeeded":
        if abs(amount_val - float(order.total)) > 0.01:
            raise HTTPException(
                status_code=400,
                detail="Payment amount does not match order total",
            )

        db.add(
            PaymentEvent(
                id=event_id,
                order_id=order.id,
                event_type=event_type,
                amount=amount_val,
            )
        )
        order.payment_status = "SUCCEEDED"
        if order.status == "PLACED":
            order.status = "ACCEPTED"
            order.accepted_at = utc_now()
            db.add(
                OrderStatusHistory(
                    order_id=order.id,
                    from_status="PLACED",
                    to_status="ACCEPTED",
                    changed_by="payment_webhook",
                    note=f"Payment succeeded ({event_id})",
                )
            )
    elif event_type == "payment.failed":
        db.add(
            PaymentEvent(
                id=event_id,
                order_id=order.id,
                event_type=event_type,
                amount=amount_val,
            )
        )
        if order.payment_status != "SUCCEEDED":
            order.payment_status = "FAILED"
    else:
        db.add(
            PaymentEvent(
                id=event_id,
                order_id=order.id,
                event_type=event_type,
                amount=amount_val,
            )
        )

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        return {
            "received": True,
            "duplicate": True,
            "status": "already_processed",
            "order_id": order.id,
        }

    await db.refresh(order)
    if event_type == "payment.succeeded" and order.status == "ACCEPTED":
        await publish_order_event(
            order.id,
            "status_changed",
            {"status": order.status, "payment_status": order.payment_status},
        )

    return {
        "received": True,
        "duplicate": False,
        "order_id": order.id,
        "order_status": order.status,
        "payment_status": order.payment_status,
    }


@router.post("/pay/{order_id}")
async def pay_order_from_ui(
    order_id: str,
    user=Depends(require_roles("customer")),
    db: AsyncSession = Depends(get_db),
):
    """Safe checkout endpoint for Tomato Land UPI, Card, and Cash on Delivery buttons."""
    user_id = user["id"] if isinstance(user, dict) else user.id
    user_role = user["role"] if isinstance(user, dict) else user.role

    order_res = await db.execute(
        select(Order).where(Order.id == order_id).with_for_update()
    )
    order = order_res.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if user_role != "admin" and order.customer_id != user_id:
        raise HTTPException(status_code=403, detail="You can only pay for your own order")
    if order.status == "CANCELLED":
        raise HTTPException(status_code=409, detail="Cannot pay for a cancelled order")

    if order.payment_status == "SUCCEEDED":
        return {
            "paid": True,
            "duplicate": True,
            "order_id": order.id,
            "order_status": order.status,
            "payment_status": order.payment_status,
        }

    event_id = f"pay_ui_{uuid.uuid4().hex[:12]}"
    db.add(
        PaymentEvent(
            id=event_id,
            order_id=order.id,
            event_type="payment.succeeded",
            amount=float(order.total),
        )
    )
    order.payment_status = "SUCCEEDED"
    if order.status == "PLACED":
        order.status = "ACCEPTED"
        order.accepted_at = utc_now()
        db.add(
            OrderStatusHistory(
                order_id=order.id,
                from_status="PLACED",
                to_status="ACCEPTED",
                changed_by=user_id,
                note=f"Paid via app checkout ({event_id})",
            )
        )

    await db.commit()
    await db.refresh(order)

    try:
        await publish_order_event(
            order.id,
            "status_changed",
            {"status": order.status, "payment_status": order.payment_status},
        )
    except Exception:
        pass

    return {
        "paid": True,
        "duplicate": False,
        "order_id": order.id,
        "order_status": order.status,
        "payment_status": order.payment_status,
    }