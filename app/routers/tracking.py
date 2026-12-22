import json
from typing import Any, Optional
import jwt
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import ALGORITHM, get_current_user
from app.config import settings
from app.database import AsyncSessionLocal, get_db
from app.geo import estimate_eta_minutes, haversine_km
from app.models import Order
from app.redis_client import redis_client

router = APIRouter(prefix="/api/orders", tags=["Tracking"])
optional_bearer = HTTPBearer(auto_error=False)


def _check_order_access(user: dict, order: Order):
    if user["role"] != "admin" and user["id"] not in {
        order.customer_id,
        order.restaurant_id,
        order.rider_id,
    }:
        raise HTTPException(
            status_code=403, detail="Not authorized to track this order"
        )


def _resolve_stream_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_bearer),
    token: Optional[str] = Query(default=None),
) -> dict:
    """Allows either Authorization Bearer header or ?token=... (useful for browser EventSource)."""
    raw_token = credentials.credentials if credentials else token
    if not raw_token:
        raise HTTPException(status_code=401, detail="Missing authentication token")
    try:
        payload = jwt.decode(raw_token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        uid, role = payload.get("sub"), payload.get("role")
        if not uid or not role:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return {"id": uid, "role": role}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def build_tracking_snapshot(order: Order) -> dict[str, Any]:
    """Combines Postgres order state with live Redis rider GPS + ETA."""
    rider_online = False
    rider_location = None
    distance_km = None
    eta_minutes = None
    heading_to = None

    if order.rider_id:
        rider_online = bool(await redis_client.exists(f"rider:{order.rider_id}:alive"))
        pos = await redis_client.geopos("riders:geo", order.rider_id)
        if pos and pos[0] is not None:
            r_lng, r_lat = float(pos[0][0]), float(pos[0][1])
            rider_location = {"lat": r_lat, "lng": r_lng}

            if order.status == "PICKED_UP":
                heading_to = "delivery"
                distance_km = round(
                    haversine_km(r_lat, r_lng, order.delivery_lat, order.delivery_lng),
                    2,
                )
                eta_minutes = estimate_eta_minutes(distance_km)
            elif order.status == "READY":
                heading_to = "pickup"
                distance_km = round(
                    haversine_km(r_lat, r_lng, order.pickup_lat, order.pickup_lng), 2
                )
                eta_minutes = estimate_eta_minutes(distance_km)

    if order.status == "DELIVERED":
        distance_km = 0.0
        eta_minutes = 0

    return {
        "order_id": order.id,
        "status": order.status,
        "payment_status": order.payment_status,
        "rider_id": order.rider_id,
        "rider_online": rider_online,
        "rider_location": rider_location,
        "heading_to": heading_to,
        "distance_km": distance_km,
        "eta_minutes": eta_minutes,
        "delay_reason": order.delay_reason,
        "pickup": {"lat": order.pickup_lat, "lng": order.pickup_lng},
        "delivery": {"lat": order.delivery_lat, "lng": order.delivery_lng},
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "accepted_at": order.accepted_at.isoformat() if order.accepted_at else None,
        "ready_at": order.ready_at.isoformat() if order.ready_at else None,
        "picked_up_at": order.picked_up_at.isoformat() if order.picked_up_at else None,
        "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
        "updated_at": order.updated_at.isoformat() if order.updated_at else None,
    }


@router.get("/{order_id}/tracking")
async def get_tracking_snapshot(
    order_id: str,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Returns the latest order status, rider GPS coordinates, distance, and ETA."""
    res = await db.execute(select(Order).where(Order.id == order_id))
    order = res.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    _check_order_access(user, order)
    return await build_tracking_snapshot(order)


@router.get("/{order_id}/stream")
@router.get("/{order_id}/track")
async def stream_order_tracking(
    order_id: str,
    request: Request,
    user: dict = Depends(_resolve_stream_user),
):
    """M5: Live Server-Sent Events (SSE) stream backed by Redis Pub/Sub."""
    channel = f"order:{order_id}:events"
    pubsub = redis_client.pubsub()

    # Subscribe FIRST so no events are missed while reading the initial snapshot
    await pubsub.subscribe(channel)

    # Read and close the DB session immediately so open streams don't hold Postgres connections
    try:
        async with AsyncSessionLocal() as db:
            res = await db.execute(select(Order).where(Order.id == order_id))
            order = res.scalar_one_or_none()
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")
            _check_order_access(user, order)
            snapshot = await build_tracking_snapshot(order)
    except Exception:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()
        raise

    async def event_generator():
        try:
            yield f"event: snapshot\ndata: {json.dumps(snapshot)}\n\n"
            if snapshot["status"] in {"DELIVERED", "CANCELLED"}:
                return

            while True:
                if await request.is_disconnected():
                    break
                msg = await pubsub.get_message(
                    ignore_subscribe_messages=True, timeout=15.0
                )
                if msg is None:
                    yield ": keepalive\n\n"
                    continue

                raw_data = msg.get("data", "{}")
                try:
                    parsed = json.loads(raw_data)
                except (ValueError, TypeError):
                    parsed = {"raw": str(raw_data)}

                event_name = parsed.get("event", "update")
                yield f"event: {event_name}\ndata: {json.dumps(parsed)}\n\n"

                if parsed.get("status") in {"DELIVERED", "CANCELLED"}:
                    break
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.aclose()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )