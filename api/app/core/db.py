"""asyncpg pool owned by the FastAPI lifespan. Handlers never open their own connections."""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

import asyncpg
from fastapi import HTTPException, Request, status

from app.core.config import Settings


async def create_pool(settings: Settings) -> asyncpg.Pool:
    dsn = settings.database_url.get_secret_value()
    if not dsn:
        raise RuntimeError("DATABASE_URL is not set")
    # statement_cache_size=0: Supabase's pooler (pgbouncer, transaction mode) rejects prepared statements.
    # max_inactive_connection_lifetime: recycle idle connections well before the pooler or the network drops them,
    # so a request does not land on a connection that died while idle (seen as WinError 64 on the first real run).
    return await asyncpg.create_pool(
        dsn, min_size=1, max_size=10, statement_cache_size=0, command_timeout=30, max_inactive_connection_lifetime=60
    )


# Raised when the connection itself breaks (reset, DNS, closed), as opposed to a query or business-rule error.
CONNECTION_ERRORS = (OSError, asyncpg.PostgresConnectionError, asyncpg.InterfaceError)


async def with_db_retry[T](call: Callable[[], Awaitable[T]], *, delay: float = 0.25) -> T:
    """Run a store call; if the connection broke, retry once, then answer 503 instead of a raw 500.
    Safe for the create paths because each is one transaction: a connection that died mid-way rolled it back."""
    for attempt in (1, 2):
        try:
            return await call()
        except CONNECTION_ERRORS:
            if attempt == 1:
                await asyncio.sleep(delay)
    raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, {"code": "unavailable", "message": "temporarily unavailable"})



def get_pool(request: Request) -> asyncpg.Pool:
    pool: asyncpg.Pool = request.app.state.pool
    return pool
