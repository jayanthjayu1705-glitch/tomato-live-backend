from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models import User, new_id

router = APIRouter(prefix="/api/auth", tags=["Auth"])


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=4, max_length=100)
    role: Literal["customer", "restaurant", "rider", "admin"] = "customer"
    capacity: int = Field(default=2, ge=1, le=10)
    lat: Optional[float] = 12.9716
    lng: Optional[float] = 77.5946


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register", status_code=201)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email.lower()))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email is already registered")

    prefix = body.role[:3]
    user = User(
        id=new_id(prefix),
        name=body.name,
        email=body.email.lower(),
        password_hash=hash_password(body.password),
        role=body.role,
        capacity=body.capacity if body.role == "rider" else 1,
        lat=body.lat if body.role == "restaurant" else None,
        lng=body.lng if body.role == "restaurant" else None,
    )
    db.add(user)
    await db.commit()
    token = create_access_token(user.id, user.role)
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "capacity": user.capacity,
        "token": token,
    }


@router.post("/login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email.lower()))
    user = result.scalar_one_or_none()
    if not user or not verify_password(body.password, user.password_hash or ""):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user.id, user.role)
    return {
        "id": user.id,
        "name": user.name,
        "role": user.role,
        "capacity": user.capacity,
        "token": token,
    }


@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)):
    return current_user