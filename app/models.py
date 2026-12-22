import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String
from app.database import Base


def new_id(prefix: str = "") -> str:
    short = uuid.uuid4().hex[:12]
    return f"{prefix}_{short}" if prefix else short


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: new_id("usr"))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=True, index=True)
    password_hash = Column(String, nullable=True)
    # Role: "customer", "restaurant", "rider", or "admin"
    role = Column(String, nullable=False, index=True)
    # Used for riders: max active orders they can carry at once
    capacity = Column(Integer, nullable=False, default=2)
    # Used for restaurants: fixed kitchen coordinates
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=lambda: new_id("ord"))
    customer_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    rider_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)

    # Legal statuses: PLACED -> ACCEPTED -> READY -> PICKED_UP -> DELIVERED (or CANCELLED)
    status = Column(String, nullable=False, default="PLACED", index=True)
    items = Column(JSON, nullable=False, default=list)
    total = Column(Float, nullable=False)

    pickup_lat = Column(Float, nullable=False)
    pickup_lng = Column(Float, nullable=False)
    delivery_lat = Column(Float, nullable=False)
    delivery_lng = Column(Float, nullable=False)

    # Payment state (M6): order can only move to ACCEPTED after SUCCEEDED
    payment_status = Column(String, nullable=False, default="PENDING")

    # Stops duplicate orders if customer taps "Order" twice (M2)
    idempotency_key = Column(String, unique=True, nullable=True, index=True)

    # Stores AI-classified delay reason for ops (M7)
    delay_reason = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    accepted_at = Column(DateTime(timezone=True), nullable=True)
    ready_at = Column(DateTime(timezone=True), nullable=True)
    picked_up_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)


class DeliveryOffer(Base):
    __tablename__ = "delivery_offers"

    id = Column(String, primary_key=True, default=lambda: new_id("ofr"))
    order_id = Column(String, ForeignKey("orders.id"), nullable=False, index=True)
    rider_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    # Status: PENDING, ACCEPTED, EXPIRED, CANCELLED
    status = Column(String, nullable=False, default="PENDING", index=True)
    offered_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)


class PaymentEvent(Base):
    __tablename__ = "payment_events"

    # Event ID from payment webhook is Primary Key -> stops replay duplicates (M6)
    id = Column(String, primary_key=True)
    order_id = Column(String, nullable=False, index=True)
    event_type = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    processed_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    id = Column(String, primary_key=True, default=lambda: new_id("hst"))
    order_id = Column(String, ForeignKey("orders.id"), nullable=False, index=True)
    from_status = Column(String, nullable=True)
    to_status = Column(String, nullable=False)
    changed_by = Column(String, nullable=False)
    note = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)