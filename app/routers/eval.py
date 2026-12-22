import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import create_access_token, hash_password
from app.config import settings
from app.database import get_db
from app.models import User

router = APIRouter(prefix="/api/eval", tags=["Evaluation"])


class NearLocation(BaseModel):
    lat: float = 12.9716
    lng: float = 77.5946


class EvalActorsRequest(BaseModel):
    riders: int = Field(default=1, ge=0, le=200)
    restaurants: int = Field(default=1, ge=0, le=50)
    customers: int = Field(default=1, ge=0, le=200)
    near: Optional[NearLocation] = None
    rider_capacity: int = Field(default=2, ge=1, le=10)


@router.post("/actors")
async def create_eval_actors(
    body: EvalActorsRequest,
    db: AsyncSession = Depends(get_db),
):
    """Competition test hook: creates riders, restaurants, and customers with JWT tokens."""
    if not getattr(settings, "ENABLE_EVAL_HOOKS", False):
        raise HTTPException(status_code=403, detail="Eval hooks are disabled")

    base_lat = body.near.lat if body.near else 12.9716
    base_lng = body.near.lng if body.near else 77.5946
    tag = uuid.uuid4().hex[:6]
    pw_hash = hash_password("evalpass123")

    riders_out = []
    restaurants_out = []
    customers_out = []

    for i in range(body.riders):
        uid = f"rid_{uuid.uuid4().hex[:10]}"
        user = User(
            id=uid,
            name=f"Eval Rider {i + 1}",
            email=f"rider_{tag}_{i}@eval.local",
            password_hash=pw_hash,
            role="rider",
            lat=base_lat + (i * 0.0005),
            lng=base_lng + (i * 0.0005),
            capacity=body.rider_capacity,
        )
        db.add(user)
        token = create_access_token({"sub": uid, "role": "rider"})
        riders_out.append(
            {
                "id": uid,
                "token": token,
                "capacity": body.rider_capacity,
            }
        )

    for i in range(body.restaurants):
        uid = f"res_{uuid.uuid4().hex[:10]}"
        user = User(
            id=uid,
            name=f"Eval Restaurant {i + 1}",
            email=f"rest_{tag}_{i}@eval.local",
            password_hash=pw_hash,
            role="restaurant",
            lat=base_lat,
            lng=base_lng,
        )
        db.add(user)
        token = create_access_token({"sub": uid, "role": "restaurant"})
        restaurants_out.append({"id": uid, "token": token})

    for i in range(body.customers):
        uid = f"cus_{uuid.uuid4().hex[:10]}"
        user = User(
            id=uid,
            name=f"Eval Customer {i + 1}",
            email=f"cust_{tag}_{i}@eval.local",
            password_hash=pw_hash,
            role="customer",
        )
        db.add(user)
        token = create_access_token({"sub": uid, "role": "customer"})
        customers_out.append({"id": uid, "token": token})

    await db.commit()

    return {
        "riders": riders_out,
        "restaurants": restaurants_out,
        "customers": customers_out,
    }