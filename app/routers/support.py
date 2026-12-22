import json
from typing import Any
import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import Order
from app.routers.tracking import build_tracking_snapshot

router = APIRouter(tags=["AI Support"])
ops_router = APIRouter(prefix="/api/ops", tags=["Ops"])


class SupportAskRequest(BaseModel):
    order_id: str
    message: str


class OrderSupportRequest(BaseModel):
    message: str


def _classify_delay_reason(snapshot: dict[str, Any]) -> str:
    """Grounded delay classification based purely on real DB + Redis facts."""
    status = snapshot.get("status")
    if status == "DELIVERED":
        return "none_delivered"
    if status == "CANCELLED":
        return "order_cancelled"
    if status == "PLACED" and snapshot.get("payment_status") != "SUCCEEDED":
        return "awaiting_payment"
    if status == "ACCEPTED":
        return "restaurant_preparing"
    if status == "READY" and not snapshot.get("rider_id"):
        return "waiting_for_rider"
    if snapshot.get("rider_id") and not snapshot.get("rider_online"):
        return "rider_offline"
    if status == "PICKED_UP":
        dist = snapshot.get("distance_km")
        if dist is not None and dist > 5.0:
            return "long_distance_transit"
        return "in_transit"
    return "on_track"


def _build_grounded_fallback(snapshot: dict[str, Any], delay_reason: str) -> str:
    """Deterministic grounded answer if Gemini API key is missing or rate-limited."""
    status = snapshot.get("status", "UNKNOWN")
    eta = snapshot.get("eta_minutes")
    dist = snapshot.get("distance_km")
    rider_online = snapshot.get("rider_online")

    if status == "DELIVERED":
        return f"Your order {snapshot['order_id']} has been DELIVERED."
    if status == "CANCELLED":
        return f"Your order {snapshot['order_id']} was CANCELLED."
    if delay_reason == "awaiting_payment":
        return f"Your order {snapshot['order_id']} is currently PLACED and waiting for payment confirmation."
    if delay_reason == "restaurant_preparing":
        return f"Your order {snapshot['order_id']} is ACCEPTED and currently being prepared by the restaurant."
    if delay_reason == "waiting_for_rider":
        return f"Your order {snapshot['order_id']} is READY and we are currently assigning the nearest available rider."
    if delay_reason == "rider_offline":
        return f"Your order {snapshot['order_id']} is {status}, and the assigned rider is currently offline (no GPS ping in the last 60s)."
    if status == "PICKED_UP":
        return (
            f"Your order {snapshot['order_id']} is PICKED_UP and on the way. "
            f"Distance left: {dist if dist is not None else 'N/A'} km, "
            f"ETA: {eta if eta is not None else 'N/A'} min "
            f"(rider {'online' if rider_online else 'offline'})."
        )
    return f"Your order {snapshot['order_id']} is currently {status}."


async def _call_gemini_grounded(
    question: str, snapshot: dict[str, Any], delay_reason: str
) -> tuple[str, str]:
    """Calls Gemini with strict fact-grounding prompt; falls back cleanly if unavailable."""
    api_key = getattr(settings, "GEMINI_API_KEY", None)
    if not api_key:
        return _build_grounded_fallback(snapshot, delay_reason), "fallback"

    system_prompt = (
        "You are Tomato Live customer support. Answer strictly using ONLY the JSON facts provided. "
        "NEVER invent a status, ETA, distance, or rider location. Be concise (1-2 sentences)."
    )
    user_prompt = (
        f"Customer question: {question}\n"
        f"Verified live facts: {json.dumps(snapshot)}\n"
        f"Classified delay_reason: {delay_reason}"
    )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": user_prompt}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 120},
    }

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                if text:
                    return text, "gemini"
    except Exception:
        pass

    return _build_grounded_fallback(snapshot, delay_reason), "fallback"


async def _answer_order_support(
    order_id: str,
    message: str,
    user: dict,
    db: AsyncSession,
) -> dict[str, Any]:
    res = await db.execute(select(Order).where(Order.id == order_id))
    order = res.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if user["role"] != "admin" and user["id"] not in {
        order.customer_id,
        order.restaurant_id,
        order.rider_id,
    }:
        raise HTTPException(
            status_code=403, detail="Not authorized to access this order's support"
        )

    snapshot = await build_tracking_snapshot(order)
    delay_reason = _classify_delay_reason(snapshot)

    if order.delay_reason != delay_reason:
        order.delay_reason = delay_reason
        await db.commit()

    reply, provider = await _call_gemini_grounded(message, snapshot, delay_reason)

    return {
        "order_id": order.id,
        "reply": reply,
        "delay_reason": delay_reason,
        "ai_provider": provider,
        "facts_used": {
            "status": snapshot["status"],
            "payment_status": snapshot["payment_status"],
            "rider_id": snapshot["rider_id"],
            "rider_online": snapshot["rider_online"],
            "distance_km": snapshot["distance_km"],
            "eta_minutes": snapshot["eta_minutes"],
        },
    }


@router.post("/api/support/ask")
async def support_ask(
    body: SupportAskRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """M7 required contract endpoint: answers using real DB + Redis facts."""
    return await _answer_order_support(body.order_id, body.message, user, db)


@router.post("/api/orders/{order_id}/support")
async def order_support_alias(
    order_id: str,
    body: OrderSupportRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Alias kept so Tomato Land frontend AI drawer continues working cleanly."""
    return await _answer_order_support(order_id, body.message, user, db)


@ops_router.get("/delayed")
async def list_delayed_orders(
    db: AsyncSession = Depends(get_db),
):
    """Ops view returning active orders with their classified delay_reason."""
    res = await db.execute(
        select(Order).where(Order.status.notin_(["DELIVERED", "CANCELLED"]))
    )
    orders = res.scalars().all()
    items = []
    for order in orders:
        snapshot = await build_tracking_snapshot(order)
        reason = _classify_delay_reason(snapshot)
        items.append(
            {
                "order_id": order.id,
                "status": order.status,
                "delay_reason": reason,
                "rider_id": order.rider_id,
                "rider_online": snapshot["rider_online"],
                "eta_minutes": snapshot["eta_minutes"],
            }
        )
    return {"delayed_orders": items, "count": len(items)}       