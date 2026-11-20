"""`/health` is public liveness for Render. `/v1/health` proves auth + database end to end."""
from __future__ import annotations

from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends

from app.core.auth import User, current_user
from app.core.db import get_pool

router = APIRouter()


@router.get("/health")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/v1/health")
async def authenticated_health(
    user: Annotated[User, Depends(current_user)],
    pool: Annotated[asyncpg.Pool, Depends(get_pool)],
) -> dict[str, str]:
    async with pool.acquire() as conn:
        await conn.fetchval("select 1")
    return {"status": "ok", "user_id": user.id}
