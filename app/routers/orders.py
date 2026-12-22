import json
from typing import Any, Optional
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import (
    DeliveryOffer,
    Order,
    OrderStatusHistory,
    User,
    new_id,
    utc_now,
)
from app.redis_client import redis_client

router = APIRouter(prefix="/api/orders", tags=["Orders"])

# M2: Strict allowed transitions map (State Machine)
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "PLACED": {"ACCEPTED", "CANCELLED"},
    "ACCEPTED": {"READY", "CANCELLED"},
    "READY": {"PICKED_UP", "CANCELLED"},
    "PICKED_UP": {"DELIVERED"},
    "DELIVERED": set(),
    "CANCELLED": set(),
}


class CreateOrderRequest(BaseModel):
    restaurant_id: str = Field(min_length=1)
    items: list[dict[str, Any]] = Field(default_factory=list)
    total: Optional[float] = Field(default=None, gt=0)
    pickup_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    pickup_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    delivery_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    delivery_lng: Optional[float] = Field(default=None, ge=-180, le=180)


class UpdateStatusRequest(BaseModel):
    status: str = Field(min_length=1)
    note: Optional[str] = None


def serialize_order(order: Order) -> dict[str, Any]:
    return {
        "id": order.id,
        "status": order.status,
        "total": order.total,
        "payment_status": order.payment_status,
        "customer_id": order.customer_id,
        "restaurant_id": order.restaurant_id,
        "rider_id": order.rider_id,
        "items": order.items,
        "pickup": {"lat": order.pickup_lat, "lng": order.pickup_lng},
        "delivery": {"lat": order.delivery_lat, "lng": order.delivery_lng},
        "delay_reason": order.delay_reason,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        "accepted_at": order.accepted_at.isoformat() if order.accepted_at else None,
        "ready_at": order.ready_at.isoformat() if order.ready_at else None,
        "picked_up_at": order.picked_up_at.isoformat() if order.picked_up_at else None,
        "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
    }


async def publish_order_event(order_id: str, event_type: str, payload: dict[str, Any]):
    """Sends a live message to Redis so the customer's tracking stream gets it immediately."""
    message = {"event": event_type, "order_id": order_id, **payload}
    try:
        await redis_client.publish(f"order:{order_id}:events", json.dumps(message))
    except Exception:
        # Don't fail a saved database order just because a live push had a hiccup
        pass


@router.post("", status_code=201)
async def create_order(
    body: CreateOrderRequest,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    user: dict = Depends(require_roles("customer")),
    db: AsyncSession = Depends(get_db),
):
    clean_key = idempotency_key.strip() if idempotency_key and idempotency_key.strip() else None

    # M2: If this Idempotency-Key was already used, return the exact same order
    if clean_key:
        existing_res = await db.execute(
            select(Order).where(Order.idempotency_key == clean_key)
        )
        existing = existing_res.scalar_one_or_none()
        if existing:
            if existing.customer_id != user["id"] and user["role"] != "admin":
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency-Key already belongs to another customer",
                )
            return serialize_order(existing)

    # Confirm the restaurant exists
    rest_res = await db.execute(
        select(User).where(User.id == body.restaurant_id, User.role == "restaurant")
    )
    restaurant = rest_res.scalar_one_or_none()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    # Calculate total from items if caller didn't pass total directly
    computed_total = 0.0
    for item in body.items:
        try:
            qty = float(item.get("qty", item.get("quantity", 1)))
            price = float(item.get("price", 0))
            if qty < 0 or price < 0:
                raise HTTPException(status_code=422, detail="Item qty/price cannot be negative")
            computed_total += qty * price
        except (ValueError, TypeError):
            raise HTTPException(status_code=422, detail="Invalid item price or quantity")

    final_total = round(body.total if body.total is not None else computed_total, 2)
    if final_total <= 0:
        raise HTTPException(status_code=422, detail="Order total must be greater than 0")

    pickup_lat = body.pickup_lat if body.pickup_lat is not None else (restaurant.lat or 12.9716)
    pickup_lng = body.pickup_lng if body.pickup_lng is not None else (restaurant.lng or 77.5946)
    delivery_lat = body.delivery_lat if body.delivery_lat is not None else pickup_lat + 0.01
    delivery_lng = body.delivery_lng if body.delivery_lng is not None else pickup_lng + 0.01

    order = Order(
        id=new_id("ord"),
        customer_id=user["id"],
        restaurant_id=restaurant.id,
        status="PLACED",
        items=body.items,
        total=final_total,
        pickup_lat=pickup_lat,
        pickup_lng=pickup_lng,
        delivery_lat=delivery_lat,
        delivery_lng=delivery_lng,
        payment_status="PENDING",
        idempotency_key=clean_key,
    )
    db.add(order)
    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=None,
            to_status="PLACED",
            changed_by=user["id"],
            note="Order created",
        )
    )

    try:
        await db.commit()
    except IntegrityError:
        # Handles race condition: two identical requests arrived at the exact same millisecond
        await db.rollback()
        if clean_key:
            existing_res = await db.execute(
                select(Order).where(Order.idempotency_key == clean_key)
            )
            existing = existing_res.scalar_one_or_none()
            if existing:
                return serialize_order(existing)
        raise HTTPException(status_code=409, detail="Duplicate order conflict")

    await db.refresh(order)
    return serialize_order(order)


@router.get("")
async def list_orders(
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Order).order_by(Order.created_at.desc()).limit(50)
    if user["role"] == "customer":
        query = query.where(Order.customer_id == user["id"])
    elif user["role"] == "restaurant":
        query = query.where(Order.restaurant_id == user["id"])
    elif user["role"] == "rider":
        query = query.where(Order.rider_id == user["id"])

    result = await db.execute(query)
    return {"orders": [serialize_order(o) for o in result.scalars().all()]}


@router.get("/{order_id}")
async def get_order(
    order_id: str,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if user["role"] != "admin" and user["id"] not in {
        order.customer_id,
        order.restaurant_id,
        order.rider_id,
    }:
        raise HTTPException(status_code=403, detail="Not authorized to view this order")

    return serialize_order(order)


@router.post("/{order_id}/status")
async def update_order_status(
    order_id: str,
    body: UpdateStatusRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    new_status = body.status.strip().upper()
    if new_status not in ALLOWED_TRANSITIONS:
        raise HTTPException(status_code=422, detail=f"Unknown status '{new_status}'")

    # Row lock (FOR UPDATE) stops two simultaneous status updates from colliding
    result = await db.execute(
        select(Order).where(Order.id == order_id).with_for_update()
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Role & ownership checks
    role = user["role"]
    uid = user["id"]
    if role == "customer":
        if order.customer_id != uid or new_status != "CANCELLED":
            raise HTTPException(
                status_code=403, detail="Customers can only cancel their own orders"
            )
    elif role == "restaurant":
        if order.restaurant_id != uid:
            raise HTTPException(status_code=403, detail="Not your restaurant's order")
        if new_status not in {"ACCEPTED", "READY", "CANCELLED"}:
            raise HTTPException(
                status_code=403,
                detail="Restaurants can only move orders to ACCEPTED, READY, or CANCELLED",
            )
    elif role == "rider":
        if order.rider_id != uid or new_status not in {"PICKED_UP", "DELIVERED"}:
            raise HTTPException(
                status_code=403,
                detail="Assigned rider can only mark orders PICKED_UP or DELIVERED",
            )
    elif role != "admin":
        raise HTTPException(status_code=403, detail="Invalid role")

    # Enforce strict state machine transitions
    old_status = order.status
    if new_status not in ALLOWED_TRANSITIONS[old_status]:
        raise HTTPException(
            status_code=409,
            detail=f"Illegal status transition from {old_status} to {new_status}",
        )

    # M6 rule: Order can only be ACCEPTED after payment succeeds
    if new_status == "ACCEPTED" and order.payment_status != "SUCCEEDED":
        raise HTTPException(
            status_code=409,
            detail="Cannot accept order before payment succeeds",
        )

    now = utc_now()
    order.status = new_status
    order.updated_at = now
    if new_status == "ACCEPTED":
        order.accepted_at = now
    elif new_status == "READY":
        order.ready_at = now
    elif new_status == "PICKED_UP":
        order.picked_up_at = now
    elif new_status == "DELIVERED":
        order.delivered_at = now
    elif new_status == "CANCELLED":
        # Cancel any waiting rider offers for this order
        await db.execute(
            update(DeliveryOffer)
            .where(DeliveryOffer.order_id == order.id, DeliveryOffer.status == "PENDING")
            .values(status="CANCELLED")
        )

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=old_status,
            to_status=new_status,
            changed_by=uid,
            note=body.note,
        )
    )

    # Commit DB FIRST so background worker always sees status == READY
    await db.commit()
    await db.refresh(order)

    # Keep Redis tracking state in sync for live ETA calculations
    if new_status == "READY":
        await redis_client.rpush("dispatch:queue", order.id)
    elif new_status == "PICKED_UP" and order.rider_id:
        await redis_client.hset(
            f"order:{order.id}:dest",
            mapping={
                "pickup_lat": str(order.pickup_lat),
                "pickup_lng": str(order.pickup_lng),
                "delivery_lat": str(order.delivery_lat),
                "delivery_lng": str(order.delivery_lng),
                "rider_id": order.rider_id,
                "status": "PICKED_UP",
            },
        )
        await redis_client.expire(f"order:{order.id}:dest", 7200)
    elif new_status in {"DELIVERED", "CANCELLED"}:
        pipe = redis_client.pipeline()
        if order.rider_id:
            pipe.srem(f"rider:{order.rider_id}:active_orders", order.id)
        pipe.delete(f"order:{order.id}:dest")
        await pipe.execute()

    await publish_order_event(
        order.id,
        "status_changed",
        {"status": order.status, "rider_id": order.rider_id},
    )

    return serialize_order(order)