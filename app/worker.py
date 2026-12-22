import asyncio
import logging
import time
from datetime import timedelta
from sqlalchemy import func, select
from app.database import AsyncSessionLocal
from app.models import DeliveryOffer, Order, User, new_id, utc_now
from app.redis_client import redis_client

logger = logging.getLogger("tomato.worker")

DISPATCH_QUEUE = "dispatch:queue"
TIMEOUT_ZSET = "dispatch:timeouts"
OFFER_TTL_SECONDS = 30
SEARCH_RADIUS_KM = 15.0
RETRY_DELAY_SECONDS = 2

_wake_event: asyncio.Event | None = None


def wake_timeout_loop():
    """Wakes up the timeout watcher immediately when a new offer or retry is scheduled."""
    if _wake_event is not None:
        _wake_event.set()


async def try_dispatch_order(order_id: str):
    """
    Finds the nearest online rider with free capacity and creates a 30s offer.
    Never runs inside the HTTP request!
    """
    # 1. Quick read to find pickup GPS coordinates
    async with AsyncSessionLocal() as db:
        order_peek = await db.execute(
            select(
                Order.status, Order.rider_id, Order.pickup_lat, Order.pickup_lng
            ).where(Order.id == order_id)
        )
        row = order_peek.first()
        if not row or row.status != "READY" or row.rider_id is not None:
            return
        pickup_lat, pickup_lng = row.pickup_lat, row.pickup_lng

    # 2. Query Redis GEO for nearest riders (sorted closest-first)
    candidates = await redis_client.geosearch(
        "riders:geo",
        longitude=pickup_lng,
        latitude=pickup_lat,
        radius=SEARCH_RADIUS_KM,
        unit="km",
        sort="ASC",
        count=100,
        withdist=True,
    )

    online_candidates: list[tuple[str, float]] = []
    if candidates:
        pipe = redis_client.pipeline()
        for rid, _dist in candidates:
            pipe.exists(f"rider:{rid}:alive")
        alive_flags = await pipe.execute()
        for (rid, dist), is_alive in zip(candidates, alive_flags):
            if is_alive:
                online_candidates.append((rid, float(dist)))

    if not online_candidates:
        # No online rider right now -> retry in 2 seconds
        await redis_client.zadd(
            TIMEOUT_ZSET, {f"retry:{order_id}": time.time() + RETRY_DELAY_SECONDS}
        )
        wake_timeout_loop()
        return

    # 3. Short, locked Postgres transaction to create the offer safely
    now = utc_now()
    expires_at = now + timedelta(seconds=OFFER_TTL_SECONDS)
    chosen_offer_id = None
    chosen_rider_id = None
    chosen_dist = None

    async with AsyncSessionLocal() as db:
        # Lock 1: Order row (prevents 2 parallel workers from double-offering)
        order_res = await db.execute(
            select(Order).where(Order.id == order_id).with_for_update()
        )
        order = order_res.scalar_one_or_none()
        if not order or order.status != "READY" or order.rider_id is not None:
            return

        # Skip if there is already a live PENDING offer waiting for a response
        live_offer_res = await db.execute(
            select(DeliveryOffer.id).where(
                DeliveryOffer.order_id == order_id,
                DeliveryOffer.status == "PENDING",
                DeliveryOffer.expires_at > now,
            )
        )
        if live_offer_res.first():
            return

        # Skip riders who already ignored/expired on this order
        past_res = await db.execute(
            select(DeliveryOffer.rider_id).where(
                DeliveryOffer.order_id == order_id,
                DeliveryOffer.status.in_(["EXPIRED", "CANCELLED"]),
            )
        )
        excluded_ids = {r[0] for r in past_res.all()}

        candidate_ids = [rid for rid, _ in online_candidates if rid not in excluded_ids]
        if not candidate_ids:
            await redis_client.zadd(
                TIMEOUT_ZSET, {f"retry:{order_id}": time.time() + RETRY_DELAY_SECONDS}
            )
            wake_timeout_loop()
            return

        # Load capacities for all candidate riders in one query
        cap_res = await db.execute(
            select(User.id, User.capacity).where(
                User.id.in_(candidate_ids), User.role == "rider"
            )
        )
        capacities = {r.id: r.capacity for r in cap_res.all()}

        # Count active assigned orders per rider
        active_res = await db.execute(
            select(Order.rider_id, func.count(Order.id))
            .where(
                Order.rider_id.in_(candidate_ids),
                Order.status.in_(["READY", "PICKED_UP"]),
            )
            .group_by(Order.rider_id)
        )
        active_counts = {r[0]: r[1] for r in active_res.all()}

        # Count pending live offers per rider so orders spread evenly across 100 riders
        pending_res = await db.execute(
            select(DeliveryOffer.rider_id, func.count(DeliveryOffer.id))
            .where(
                DeliveryOffer.rider_id.in_(candidate_ids),
                DeliveryOffer.status == "PENDING",
                DeliveryOffer.expires_at > now,
            )
            .group_by(DeliveryOffer.rider_id)
        )
        pending_counts = {r[0]: r[1] for r in pending_res.all()}

        for rid, dist in online_candidates:
            if rid in excluded_ids or rid not in capacities:
                continue
            if active_counts.get(rid, 0) + pending_counts.get(rid, 0) >= capacities[rid]:
                continue

            # Lock 2: Rider User row (matches accept's exact lock order: Order -> User -> Offer)
            rider_res = await db.execute(
                select(User).where(User.id == rid).with_for_update()
            )
            rider = rider_res.scalar_one_or_none()
            if not rider:
                continue

            # Re-verify load under the lock
            a_cnt = (
                await db.execute(
                    select(func.count(Order.id)).where(
                        Order.rider_id == rid,
                        Order.status.in_(["READY", "PICKED_UP"]),
                    )
                )
            ).scalar_one()
            p_cnt = (
                await db.execute(
                    select(func.count(DeliveryOffer.id)).where(
                        DeliveryOffer.rider_id == rid,
                        DeliveryOffer.status == "PENDING",
                        DeliveryOffer.expires_at > now,
                    )
                )
            ).scalar_one()

            if a_cnt + p_cnt >= rider.capacity:
                continue

            offer = DeliveryOffer(
                id=new_id("ofr"),
                order_id=order.id,
                rider_id=rid,
                status="PENDING",
                offered_at=now,
                expires_at=expires_at,
            )
            db.add(offer)
            await db.commit()
            chosen_offer_id = offer.id
            chosen_rider_id = rid
            chosen_dist = dist
            break

    if chosen_offer_id:
        await redis_client.zadd(
            TIMEOUT_ZSET,
            {f"offer:{chosen_offer_id}:{order_id}": expires_at.timestamp()},
        )
        wake_timeout_loop()
        logger.info(
            "Offered order %s to rider %s (%.2f km away, expires in %ss)",
            order_id,
            chosen_rider_id,
            chosen_dist,
            OFFER_TTL_SECONDS,
        )
    else:
        await redis_client.zadd(
            TIMEOUT_ZSET, {f"retry:{order_id}": time.time() + RETRY_DELAY_SECONDS}
        )
        wake_timeout_loop()


async def dispatch_loop(worker_num: int):
    """Continuously listens to Redis queue and dispatches READY orders."""
    while True:
        try:
            # Timeout of 25s keeps Upstash command usage tiny while waking up instantly on RPUSH
            item = await redis_client.blpop(DISPATCH_QUEUE, timeout=25)
            if item:
                _, order_id = item
                await try_dispatch_order(order_id)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.exception("Dispatch worker %s error: %s", worker_num, exc)
            await asyncio.sleep(1)


async def _handle_due_timeout(entry: str):
    if entry.startswith("retry:"):
        order_id = entry.split(":", 1)[1]
        await redis_client.rpush(DISPATCH_QUEUE, order_id)
        return

    if entry.startswith("offer:"):
        parts = entry.split(":", 2)
        if len(parts) != 3:
            return
        _, offer_id, order_id = parts
        should_retry = False

        async with AsyncSessionLocal() as db:
            order_res = await db.execute(
                select(Order).where(Order.id == order_id).with_for_update()
            )
            order = order_res.scalar_one_or_none()
            offer_res = await db.execute(
                select(DeliveryOffer)
                .where(DeliveryOffer.id == offer_id)
                .with_for_update()
            )
            offer = offer_res.scalar_one_or_none()
            if (
                offer
                and offer.status == "PENDING"
                and offer.expires_at <= utc_now()
            ):
                offer.status = "EXPIRED"
                await db.commit()
                if order and order.status == "READY" and order.rider_id is None:
                    should_retry = True
                    logger.info(
                        "Offer %s expired for order %s -> re-dispatching",
                        offer_id,
                        order_id,
                    )

        if should_retry:
            await redis_client.rpush(DISPATCH_QUEUE, order_id)


async def timeout_loop():
    """Expires unanswered 30s offers and moves orders to the next nearest rider."""
    global _wake_event
    _wake_event = asyncio.Event()

    while True:
        try:
            now_ts = time.time()
            due = await redis_client.zrangebyscore(
                TIMEOUT_ZSET, "-inf", now_ts, start=0, num=100
            )
            for entry in due:
                removed = await redis_client.zrem(TIMEOUT_ZSET, entry)
                if removed:
                    await _handle_due_timeout(entry)

            # Smart sleep: checks precisely when an offer is due, naps 30s when idle
            upcoming = await redis_client.zrange(TIMEOUT_ZSET, 0, 0, withscores=True)
            if upcoming:
                wait_s = max(0.5, min(5.0, upcoming[0][1] - time.time()))
            else:
                wait_s = 30.0

            try:
                await asyncio.wait_for(_wake_event.wait(), timeout=wait_s)
            except asyncio.TimeoutError:
                pass
            _wake_event.clear()
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.exception("Timeout loop error: %s", exc)
            await asyncio.sleep(2)