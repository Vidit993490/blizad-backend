"""Create a generation, poll its job, read projects. Ownership is enforced in SQL (join on wb_projects.owner)."""
from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from app.core.auth import User, current_user
from app.core.config import Settings, get_settings
from app.core.db import get_pool, with_db_retry
from app.jobs.restyle import queue_restyle
from app.jobs.store import JobStore, QuotaExceeded, RestyleLimitExceeded
from app.pipeline.restyle import NotRestylable, RestyleInvalid

router = APIRouter(prefix="/v1")


def get_store(pool: Annotated[asyncpg.Pool, Depends(get_pool)]) -> JobStore:
    return JobStore(pool)


Store = Annotated[JobStore, Depends(get_store)]
Me = Annotated[User, Depends(current_user)]


class GenerationRequest(BaseModel):
    request: str = Field(min_length=10, max_length=4000)

    @field_validator("request")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("describe the business in at least 10 characters")
        return v


class GenerationCreated(BaseModel):
    project_id: str
    job_id: str


def _uuid(value: str) -> str:
    try:
        return str(UUID(value))
    except ValueError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "not found") from None


def _found(row: dict[str, Any] | None) -> dict[str, Any]:
    if row is None:  # same answer for "missing" and "someone else's": no existence leak
        raise HTTPException(status.HTTP_404_NOT_FOUND, "not found")
    return row


@router.post("/generations", status_code=status.HTTP_202_ACCEPTED)
async def create_generation(
    body: GenerationRequest, user: Me, store: Store, settings: Annotated[Settings, Depends(get_settings)]
) -> GenerationCreated:
    try:
        project_id, job_id = await with_db_retry(
            lambda: store.create_generation(user.id, body.request, settings.daily_generation_quota)
        )
    except QuotaExceeded:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "daily generation limit reached") from None
    return GenerationCreated(project_id=project_id, job_id=job_id)


class RestyleQueued(BaseModel):
    job_id: str


@router.post("/generations/{job_id}/restyle", status_code=status.HTTP_202_ACCEPTED)
async def restyle_generation(
    job_id: str, user: Me, store: Store, settings: Annotated[Settings, Depends(get_settings)]
) -> RestyleQueued:
    """'Try another look' for one of the caller's finished jobs: same content, new Style DNA, zero LLM calls.
    Its own daily bucket per user (settings.user_restyle_daily), never the build quota."""
    source = _found(await with_db_retry(lambda: store.get_restyle_source(user.id, _uuid(job_id), guest=False)))
    try:
        new_job = await queue_restyle(store, source, limits=[(f"restyle-user:{user.id}", settings.user_restyle_daily)])
    except NotRestylable:
        raise HTTPException(status.HTTP_409_CONFLICT, "this site was made before restyling existed") from None
    except RestyleInvalid:
        raise HTTPException(status.HTTP_409_CONFLICT, "no other look fits this site") from None
    except RestyleLimitExceeded:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "daily restyle limit reached") from None
    return RestyleQueued(job_id=new_job)


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, user: Me, store: Store) -> dict[str, Any]:
    return _found(await with_db_retry(lambda: store.get_job(user.id, _uuid(job_id))))


@router.get("/projects")
async def list_projects(user: Me, store: Store) -> list[dict[str, Any]]:
    return await with_db_retry(lambda: store.list_projects(user.id))


@router.get("/projects/{project_id}")
async def get_project(project_id: str, user: Me, store: Store) -> dict[str, Any]:
    return _found(await with_db_retry(lambda: store.get_project(user.id, _uuid(project_id))))
