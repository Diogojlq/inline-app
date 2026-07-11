from fastapi import APIRouter, HTTPException, status
from prisma import Prisma

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.domains.auth.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

db = Prisma()


@router.post(
    "/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED
)
async def register(payload: RegisterRequest):
    existing = await db.user.find_unique(where={"email": payload.email})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    org = await db.organization.create({"name": payload.org_name})
    user = await db.user.create(
        {
            "email": payload.email,
            "password_hash": hash_password(payload.password),
            "name": payload.name,
            "role": "ADMIN",
            "org_id": org.id,
        }
    )

    access = create_access_token(user.id, user.role, user.org_id)
    refresh = create_refresh_token(user.id)
    await db.refreshtoken.create(
        {
            "token": refresh,
            "user_id": user.id,
            "expires_at": _refresh_expiry(),
        }
    )
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    user = await db.user.find_unique(where={"email": payload.email})
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access = create_access_token(user.id, user.role, user.org_id)
    refresh = create_refresh_token(user.id)
    await db.refreshtoken.create(
        {
            "token": refresh,
            "user_id": user.id,
            "expires_at": _refresh_expiry(),
        }
    )
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest):
    decoded = decode_token(payload.refresh_token)
    if not decoded or decoded.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    stored = await db.refreshtoken.find_unique(where={"token": payload.refresh_token})
    if not stored or stored.revoked:
        raise HTTPException(status_code=401, detail="Refresh token revoked")

    user = await db.user.find_unique(where={"id": decoded["sub"]})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    await db.refreshtoken.update(
        where={"id": stored.id},
        data={"revoked": True},
    )

    access = create_access_token(user.id, user.role, user.org_id)
    new_refresh = create_refresh_token(user.id)
    await db.refreshtoken.create(
        {
            "token": new_refresh,
            "user_id": user.id,
            "expires_at": _refresh_expiry(),
        }
    )
    return TokenResponse(
        access_token=access,
        refresh_token=new_refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


def _refresh_expiry():
    from datetime import datetime, timedelta, timezone

    return datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
