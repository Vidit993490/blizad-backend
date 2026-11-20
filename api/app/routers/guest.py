"""Public, unauthenticated 'try the builder' endpoints. Everything a visitor can reach is capped and narrow:
Turnstile on create and restyle, a short brief, per-IP and global daily limits (restyles have their own buckets),
reads only of guest jobs by unguessable id, and no error text in the response. Disabled (503) until the guest settings
are configured. Known gap: a restyle whose render fails refunds a BUILD slot via the 0003 trigger (see JobStore.create_restyle)."""
from __future__ import annotations

import hashlib
import hmac
from typing import Annotated, Any
from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.core.config import Settings, get_settings
from app.core.db import get_pool, with_db_retry
from app.core.turnstile import Verifier, verify_turnstile
from app.jobs.restyle import queue_restyle
from app.jobs.store import IpLimitExceeded, JobStore, QuotaExceeded, RestyleLimitExceeded
from app.pipeline.restyle import NotRestylable, RestyleInvalid

router = APIRouter(prefix="/v1/guest")


def get_store(pool: Annotated[asyncpg.Pool, Depends(get_pool)]) -> JobStore:
    return JobStore(pool)


def get_verifier() -> Verifier:
    return verify_turnstile


Store = Annotated[JobStore, Depends(get_store)]
Config = Annotated[Settings, Depends(get_settings)]
Check = Annotated[Verifier, Depends(get_verifier)]


class GuestRequest(BaseModel):
    request: str = Field(min_length=10, max_length=4000)
    turnstile_token: str = Field(min_length=1, max_length=4096)


class GuestCreated(BaseModel):
    project_id: str
    job_id: str


def client_ip(request: Request, trusted_hops: int) -> str:
    """The visitor's IP. X-Forwarded-For is only believed for the number of proxies we run, taking the entry that our
    own outermost proxy appended (the right-hand side), because everything to its left is client-controlled."""
    if trusted_hops > 0:
        parts = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
        if len(parts) >= trusted_hops:
            return parts[-trusted_hops]
    return request.client.host if request.client else "unknown"


def hash_ip(ip: str, salt: str) -> str:
    return hmac.new(salt.encode(), ip.encode(), hashlib.sha256).hexdigest()


def _require_enabled(settings: Settings) -> None:
    if not settings.guest_enabled:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "guest generation is not available")


@router.post("/generations", status_code=status.HTTP_202_ACCEPTED)
async def create_guest_generation(
    body: GuestRequest, request: Request, store: Store, settings: Config, verify: Check
) -> GuestCreated:
    _require_enabled(settings)
    text = body.request.strip()
    if len(text) < 10:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "describe the business in at least 10 characters")
    if len(text) > settings.guest_max_chars:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, f"keep it under {settings.guest_max_chars} characters")
    ip = client_ip(request, settings.trusted_proxy_hops)
    if not await verify(body.turnstile_token, ip, settings.turnstile_secret.get_secret_value()):
        raise HTTPException(status.HTTP_403_FORBIDDEN, {"code": "verification_failed", "message": "verification failed"})
    try:
        ip_hash = hash_ip(ip, settings.guest_ip_salt.get_secret_value())
        project_id, job_id = await with_db_retry(
            lambda: store.create_guest_generation(
                settings.guest_owner_id, text, ip_hash=ip_hash,
                per_ip_limit=settings.guest_daily_per_ip, global_limit=settings.guest_daily_global,
            )
        )
    except IpLimitExceeded:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, {"code": "ip_limit", "message": "daily limit reached"}) from None
    except QuotaExceeded:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, {"code": "global_limit", "message": "busy today"}) from None
    return GuestCreated(project_id=project_id, job_id=job_id)


class GuestRestyle(BaseModel):
    turnstile_token: str = Field(min_length=1, max_length=4096)


class RestyleQueued(BaseModel):
    job_id: str


@router.post("/generations/{job_id}/restyle", status_code=status.HTTP_202_ACCEPTED)
async def restyle_guest_generation(
    job_id: str, body: GuestRestyle, request: Request, store: Store, settings: Config, verify: Check
) -> RestyleQueued:
    """'Try another look': same content, a new Style DNA, zero LLM calls, one render. Restyles have their own per-IP
    and global daily buckets (never the build quota). Same Turnstile check and same 404 for anything not a finished guest job."""
    _require_enabled(settings)
    key = _uuid_or_404(job_id)
    ip = client_ip(request, settings.trusted_proxy_hops)
    if not await verify(body.turnstile_token, ip, settings.turnstile_secret.get_secret_value()):
        raise HTTPException(status.HTTP_403_FORBIDDEN, {"code": "verification_failed", "message": "verification failed"})
    source = await with_db_retry(lambda: store.get_restyle_source(settings.guest_owner_id, key, guest=True))
    if source is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "not found")
    ip_hash = hash_ip(ip, settings.guest_ip_salt.get_secret_value())
    limits = [(f"restyle:{ip_hash}", settings.guest_restyle_daily_per_ip), ("restyle:global", settings.guest_restyle_daily_global)]
    try:
        new_job = await queue_restyle(store, source, limits=limits)
    except NotRestylable:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "not_restylable", "message": "this site cannot be restyled"}) from None
    except RestyleInvalid:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "restyle_failed", "message": "no other look fits this site"}) from None
    except RestyleLimitExceeded as e:
        code = "global_limit" if e.args and e.args[0] == "restyle:global" else "restyle_limit"
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, {"code": code, "message": "daily limit reached"}) from None
    return RestyleQueued(job_id=new_job)


def _uuid_or_404(value: str) -> str:
    try:
        return str(UUID(value))
    except ValueError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "not found") from None


@router.get("/jobs/{job_id}")
async def get_guest_job(job_id: str, store: Store, settings: Config) -> dict[str, Any]:
    _require_enabled(settings)
    try:
        key = str(UUID(job_id))
    except ValueError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "not found") from None
    row = await with_db_retry(lambda: store.get_guest_job(settings.guest_owner_id, key))
    if row is None:  # missing, not a guest job, or someone else's: one answer
        raise HTTPException(status.HTTP_404_NOT_FOUND, "not found")
    return row
