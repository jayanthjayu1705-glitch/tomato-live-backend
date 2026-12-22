import time
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import require_roles
from app.database import get_db
from app.geo import estimate_eta_minutes, haversine_km
from app.models import DeliveryOffer, Order, OrderStatusHistory, User, utc_now
from app.redis_client import redis_client
from app.routers.orders import publish_order_event
from app.worker import DISPATCH_QUEUE, TIMEOUT_ZSET, wake_timeout_loop

router = APIRouter(prefix="/api/riders", tags=["Riders"])


class LocationPingRequest(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)


def _check_rider_access(user: dict, rider_id: str):
    if user["role"] != "admin" and user["id"] != rider_id:
        raise HTTPException(
            status_code=403, detail="You can only access your own rider account"
        )


@router.post("/{rider_id}/location")
async def update_location(
    rider_id: str,
    body: LocationPingRequest,
    user: dict = Depends(require_roles("rider")),
):
    """M3: High-frequency GPS ping. Writes ONLY to Redis (never slow Postgres!)."""
    _check_rider_access(user, rider_id)

    now_ts = int(time.time())
    pipe = redis_client.pipeline()
    # Note: Redis GEO always takes (longitude, latitude, member)
    pipe.geoadd("riders:geo", (body.lng, body.lat, rider_id))
    # 60-second egg timer: if rider stops pinging, key vanishes -> rider is offline
    pipe.setex(f"rider:{rider_id}:alive", 60, "1")
    pipe.hset(
        f"rider:{rider_id}:meta",
        mapping={"lat": str(body.lat), "lng": str(body.lng), "updated_at": str(now_ts)},
    )
    pipe.expire(f"rider:{rider_id}:meta", 120)
    await pipe.execute()

    # If this rider is carrying active orders, push live GPS + ETA to tracking streams
    active_order_ids = await redis_client.smembers(f"rider:{rider_id}:active_orders")
    for oid in active_order_ids:
        dest = await redis_client.hgetall(f"order:{oid}:dest")
        if not dest:
            continue
        target_lat = float(
            dest["delivery_lat"]
            if dest.get("status") == "PICKED_UP"
            else dest["pickup_lat"]
        )
        target_lng = float(
            dest["delivery_lng"]
            if dest.get("status") == "PICKED_UP"
            else dest["pickup_lng"]
        )
        dist_km = haversine_km(body.lat, body.lng, target_lat, target_lng)
        eta_min = estimate_eta_minutes(dist_km)
        await publish_order_event(
            oid,
            "location_update",
            {
                "rider_id": rider_id,
                "lat": body.lat,
                "lng": body.lng,
                "distance_km": round(dist_km, 2),
                "eta_minutes": eta_min,
                "timestamp": now_ts,
            },
        )

    return {
        "rider_id": rider_id,
        "lat": body.lat,
        "lng": body.lng,
        "online": True,
        "offline_after_seconds": 60,
    }


@router.get("/{rider_id}/status")
async def get_rider_status(
    rider_id: str,
    user: dict = Depends(require_roles("rider")),
):
    """Helper endpoint to inspect whether a rider is currently online or offline."""
    _check_rider_access(user, rider_id)
    alive = await redis_client.exists(f"rider:{rider_id}:alive")
    pos = await redis_client.geopos("riders:geo", rider_id)
    location = None
    if pos and pos[0] is not None:
        location = {"lng": float(pos[0][0]), "lat": float(pos[0][1])}
    return {"rider_id": rider_id, "online": bool(alive), "location": location}


@router.get("/{rider_id}/offers")
async def get_rider_offers(
    rider_id: str,
    user: dict = Depends(require_roles("rider")),
    db: AsyncSession = Depends(get_db),
):
    """Required test hook: returns active PENDING offers for this rider."""
    _check_rider_access(user, rider_id)
    now = utc_now()
    result = await db.execute(
        select(DeliveryOffer)
        .where(
            DeliveryOffer.rider_id == rider_id,
            DeliveryOffer.status == "PENDING",
            DeliveryOffer.expires_at > now,
        )
        .order_by(DeliveryOffer.offered_at.asc())
    )
    offers = result.scalars().all()
    return {
        "offers": [
            {
                "offer_id": o.id,
                "order_id": o.order_id,
                "expires_at": o.expires_at.isoformat(),
            }
            for o in offers
        ]
    }


@router.post("/{rider_id}/offers/{offer_id}/accept")
async def accept_offer(
    rider_id: str,
    offer_id: str,
    user: dict = Depends(require_roles("rider")),
    db: AsyncSession = Depends(get_db),
):
    """
    M4: Concurrency-safe offer acceptance.
    Uses canonical lock order (Order -> Rider -> Offer) to guarantee:
    1. Zero double assignment (never 2 riders for 1 order).
    2. Never exceeds rider capacity.
    3. Zero deadlocks under parallel requests.
    """
    _check_rider_access(user, rider_id)

    # Non-locking peek to get order_id so we can lock in a safe global order
    peek_res = await db.execute(
        select(DeliveryOffer.order_id, DeliveryOffer.rider_id).where(
            DeliveryOffer.id == offer_id
        )
    )
    peek = peek_res.first()
    if not peek:
        raise HTTPException(status_code=404, detail="Offer not found")
    if peek.rider_id != rider_id:
        raise HTTPException(status_code=403, detail="This offer belongs to another rider")

    # Lock 1: Order row
    order_res = await db.execute(
        select(Order).where(Order.id == peek.order_id).with_for_update()
    )
    order = order_res.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Lock 2: Rider User row
    rider_res = await db.execute(
        select(User).where(User.id == rider_id, User.role == "rider").with_for_update()
    )
    rider = rider_res.scalar_one_or_none()
    if not rider:
        raise HTTPException(status_code=404, detail="Rider not found")

    # Lock 3: DeliveryOffer row
    offer_res = await db.execute(
        select(DeliveryOffer).where(DeliveryOffer.id == offer_id).with_for_update()
    )
    offer = offer_res.scalar_one_or_none()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")

    now = utc_now()

    if offer.status != "PENDING":
        raise HTTPException(
            status_code=409, detail=f"Offer is no longer pending (status: {offer.status})"
        )

    # Check 30-second timeout strictly inside the transaction
    if offer.expires_at <= now:
        offer.status = "EXPIRED"
        await db.commit()
        if order.status == "READY" and order.rider_id is None:
            await redis_client.rpush(DISPATCH_QUEUE, order.id)
        raise HTTPException(status_code=409, detail="Offer has expired")

    # Prevent double assignment
    if order.status != "READY" or order.rider_id is not None:
        offer.status = "CANCELLED"
        await db.commit()
        raise HTTPException(
            status_code=409, detail="Order is no longer available for assignment"
        )

    # Prevent exceeding rider capacity
    active_count_res = await db.execute(
        select(func.count(Order.id)).where(
            Order.rider_id == rider_id,
            Order.status.in_(["READY", "PICKED_UP"]),
        )
    )
    active_count = active_count_res.scalar_one()
    if active_count >= rider.capacity:
        raise HTTPException(
            status_code=409,
            detail=f"Rider capacity reached ({active_count}/{rider.capacity})",
        )

    # All checks passed! Assign order atomically
    order.rider_id = rider.id
    order.updated_at = now
    offer.status = "ACCEPTED"

    # Cancel any other pending offers for this same order
    await db.execute(
        update(DeliveryOffer)
        .where(
            DeliveryOffer.order_id == order.id,
            DeliveryOffer.id != offer.id,
            DeliveryOffer.status == "PENDING",
        )
        .values(status="CANCELLED")
    )

    db.add(
        OrderStatusHistory(
            order_id=order.id,
            from_status=order.status,
            to_status=order.status,
            changed_by=rider.id,
            note=f"Rider {rider.id} accepted offer {offer.id}",
        )
    )
    await db.commit()

    # Cache active order + coordinates in Redis so 5s location pings stay Postgres-free
    pipe = redis_client.pipeline()
    pipe.sadd(f"rider:{rider.id}:active_orders", order.id)
    pipe.hset(
        f"order:{order.id}:dest",
        mapping={
            "pickup_lat": str(order.pickup_lat),
            "pickup_lng": str(order.pickup_lng),
            "delivery_lat": str(order.delivery_lat),
            "delivery_lng": str(order.delivery_lng),
            "rider_id": rider.id,
            "status": order.status,
        },
    )
    pipe.expire(f"order:{order.id}:dest", 7200)
    pipe.zrem(TIMEOUT_ZSET, f"offer:{offer.id}:{order.id}")
    await pipe.execute()

    # Calculate initial ETA from rider's current Redis position (if known)
    eta_min = None
    pos = await redis_client.geopos("riders:geo", rider.id)
    if pos and pos[0] is not None:
        r_lng, r_lat = float(pos[0][0]), float(pos[0][1])
        dist_km = haversine_km(r_lat, r_lng, order.pickup_lat, order.pickup_lng)
        eta_min = estimate_eta_minutes(dist_km)

    await publish_order_event(
        order.id,
        "rider_assigned",
        {
            "rider_id": rider.id,
            "status": order.status,
            "eta_minutes": eta_min,
        },
    )

    return {
        "accepted": True,
        "offer_id": offer.id,
        "order_id": order.id,
        "rider_id": rider.id,
        "order_status": order.status,
        "eta_minutes": eta_min,
    }