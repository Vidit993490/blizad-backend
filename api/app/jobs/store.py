"""Every SQL statement the API and the Python worker run against the jobs tables lives here.

Contract (see 0001_init.sql): the worker claims status='queued' AND stage<>'render' and hands a finished
site to the renderer by setting stage='render', status='queued'. Every write that changes a running job is
guarded by `status = 'running'`, so a job the reaper already took back cannot be overwritten by a slow worker.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import asyncpg

MAX_ATTEMPTS = 2
STALE_AFTER = "5 minutes"
MAX_DETAIL_CHARS = 1000


@dataclass(frozen=True)
class ClaimedJob:
    id: str
    project_id: str
    request_text: str
    attempts: int


class QuotaExceeded(Exception):
    pass


class IpLimitExceeded(Exception):
    """A guest IP bucket is used up for today (the global guest cap raises QuotaExceeded)."""


class RestyleLimitExceeded(Exception):
    """A restyle bucket is used up for today. args[0] is the bucket key, so the caller can tell per-visitor from global."""


def _j(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


class JobStore:
    def __init__(self, pool: asyncpg.Pool):
        self.pool = pool

    # ---- API side -------------------------------------------------------------------------------------------

    async def create_generation(self, owner: str, request_text: str, daily_limit: int) -> tuple[str, str]:
        """Take a quota slot, create the project and queue its job: one transaction, so a failure keeps the slot."""
        async with self.pool.acquire() as conn, conn.transaction():
            if not await conn.fetchval("select wb_take_quota($1::uuid, $2)", owner, daily_limit):
                raise QuotaExceeded
            project_id = await conn.fetchval(
                "insert into wb_projects (owner, name) values ($1::uuid, 'Untitled site') returning id::text", owner
            )
            job_id = await conn.fetchval(
                "insert into wb_jobs (project_id, request_text) values ($1::uuid, $2) returning id::text",
                project_id, request_text,
            )
        return str(project_id), str(job_id)

    async def create_guest_generation(
        self, owner: str, request_text: str, *, ip_hash: str, per_ip_limit: int, global_limit: int
    ) -> tuple[str, str]:
        """Like create_generation, plus a per-IP slot. One transaction: if either limit refuses, neither slot is kept."""
        async with self.pool.acquire() as conn, conn.transaction():
            if not await conn.fetchval("select wb_take_guest_quota($1, $2)", ip_hash, per_ip_limit):
                raise IpLimitExceeded
            if not await conn.fetchval("select wb_take_quota($1::uuid, $2)", owner, global_limit):
                raise QuotaExceeded
            project_id = await conn.fetchval(
                "insert into wb_projects (owner, name, guest_ip_hash) values ($1::uuid, 'Untitled site', $2) returning id::text",
                owner, ip_hash,
            )
            job_id = await conn.fetchval(
                "insert into wb_jobs (project_id, request_text) values ($1::uuid, $2) returning id::text",
                project_id, request_text,
            )
        return str(project_id), str(job_id)

    async def get_guest_job(self, owner: str, job_id: str) -> dict[str, Any] | None:
        """Only guest-created jobs, and the preview URL only once the job has succeeded. No error text leaves here."""
        row = await self.pool.fetchrow(
            "select j.id::text, j.status, j.stage, j.error_code, v.preview_url "
            "from wb_jobs j join wb_projects p on p.id = j.project_id "
            "left join lateral (select preview_url from wb_versions where job_id = j.id order by created_at desc limit 1) v on true "
            "where j.id = $1::uuid and p.owner = $2::uuid and p.guest_ip_hash is not null",
            job_id, owner,
        )
        if row is None:
            return None
        out = dict(row)
        if out["status"] != "succeeded":
            out["preview_url"] = None
        return out

    async def get_restyle_source(self, owner: str, job_id: str, *, guest: bool) -> dict[str, Any] | None:
        """The latest version of a SUCCEEDED job the caller owns (guest jobs only on the guest door), or None. One answer
        for missing / someone else's / not finished, so nothing leaks about other people's jobs."""
        row = await self.pool.fetchrow(
            "select j.project_id::text, j.request_text, v.brief, v.plan, v.content, v.score "
            "from wb_jobs j join wb_projects p on p.id = j.project_id "
            "join lateral (select * from wb_versions where job_id = j.id order by created_at desc limit 1) v on true "
            "where j.id = $1::uuid and p.owner = $2::uuid and j.status = 'succeeded' "
            "and (p.guest_ip_hash is not null) = $3",
            job_id, owner, guest,
        )
        if row is None:
            return None
        out = dict(row)
        for col in ("brief", "plan", "content"):  # jsonb arrives as text: no codec on a pgbouncer pool
            if isinstance(out[col], str):
                out[col] = json.loads(out[col])
        return out

    async def create_restyle(
        self, source: dict[str, Any], plan: dict[str, Any], tokens: dict[str, Any], *, limits: list[tuple[str, int]],
    ) -> str:
        """Queue a render-only job for a restyled version: same project, brief and content, new plan + tokens.

        Restyles have their OWN daily buckets in wb_guest_usage (keys like 'restyle:<ip hash>'), so they never spend the
        build quota; wb_take_guest_quota is keyed by free text, so no migration was needed. One transaction: if any bucket
        is full, no slot is kept. Known, accepted gap: the 0003 refund trigger gives a BUILD slot back when any job fails,
        so a restyle whose render fails refunds a build slot it never took (rare: the same content already rendered once)."""
        async with self.pool.acquire() as conn, conn.transaction():
            for key, limit in limits:
                if not await conn.fetchval("select wb_take_guest_quota($1, $2)", key, limit):
                    raise RestyleLimitExceeded(key)
            job_id = await conn.fetchval(
                "insert into wb_jobs (project_id, request_text, status, stage) values ($1::uuid, $2, 'queued', 'render') "
                "returning id::text",
                source["project_id"], source["request_text"],
            )
            await conn.execute(
                "insert into wb_versions (project_id, job_id, brief, plan, content, review, tokens, score) "
                "values ($1::uuid, $2::uuid, $3::jsonb, $4::jsonb, $5::jsonb, $6::jsonb, $7::jsonb, $8)",
                source["project_id"], job_id, _j(source["brief"]), _j(plan), _j(source["content"]),
                _j({"status": "restyled", "regenerations": 0, "remaining": [], "dropped_patches": []}), _j(tokens), source["score"],
            )
        return str(job_id)

    async def prune_guest(self, older_than_hours: int) -> list[str]:
        """Delete guest projects (and, by cascade, their jobs and versions) older than the cutoff. Returns project ids
        so the renderer's builds directory can be cleaned to match."""
        async with self.pool.acquire() as conn, conn.transaction():
            rows = await conn.fetch(
                "delete from wb_projects where guest_ip_hash is not null "
                "and created_at < now() - make_interval(hours => $1) returning id::text",
                older_than_hours,
            )
            await conn.execute("delete from wb_guest_usage where day < current_date - 7")
        return [r["id"] for r in rows]

    async def get_job(self, owner: str, job_id: str) -> dict[str, Any] | None:
        row = await self.pool.fetchrow(
            "select j.id::text, j.project_id::text, j.status, j.stage, j.error_code, j.error_detail, j.created_at "
            "from wb_jobs j join wb_projects p on p.id = j.project_id where j.id = $1::uuid and p.owner = $2::uuid",
            job_id, owner,
        )
        return dict(row) if row else None

    async def list_projects(self, owner: str) -> list[dict[str, Any]]:
        rows = await self.pool.fetch(
            "select p.id::text, p.name, p.created_at, v.score, v.preview_url "
            "from wb_projects p left join lateral ("
            "  select score, preview_url from wb_versions where project_id = p.id order by created_at desc limit 1"
            ") v on true where p.owner = $1::uuid order by p.created_at desc limit 50",
            owner,
        )
        return [dict(r) for r in rows]

    async def get_project(self, owner: str, project_id: str) -> dict[str, Any] | None:
        row = await self.pool.fetchrow(
            "select p.id::text, p.name, p.created_at, "
            "  v.id::text as version_id, v.brief, v.plan, v.content, v.review, v.score, v.preview_url "
            "from wb_projects p left join lateral ("
            "  select * from wb_versions where project_id = p.id order by created_at desc limit 1"
            ") v on true where p.id = $1::uuid and p.owner = $2::uuid",
            project_id, owner,
        )
        if row is None:
            return None
        out = dict(row)
        for col in ("brief", "plan", "content", "review"):  # jsonb arrives as text: no codec on a pgbouncer pool
            if isinstance(out.get(col), str):
                out[col] = json.loads(out[col])
        return out

    # ---- worker side ----------------------------------------------------------------------------------------

    async def recent_styles(self, limit: int) -> list[dict[str, Any]]:
        """The Style DNA of the latest v2 versions, newest first: style_dna's anti-repetition memory. Global on purpose
        (variety is judged across everyone's sites, guests included); it carries only style ids, never content."""
        rows = await self.pool.fetch(
            "select plan->'style' as style from wb_versions where plan ? 'style' and plan->'style' <> 'null'::jsonb "
            "order by created_at desc limit $1",
            limit,
        )
        out = []
        for r in rows:
            style = json.loads(r["style"]) if isinstance(r["style"], str) else r["style"]  # jsonb arrives as text
            if isinstance(style, dict):
                out.append(style)
        return out

    async def claim(self) -> ClaimedJob | None:
        row = await self.pool.fetchrow(
            "update wb_jobs set status = 'running', locked_at = now(), attempts = attempts + 1 where id = ("
            "  select id from wb_jobs where status = 'queued' and stage <> 'render' "
            "  order by created_at for update skip locked limit 1"
            ") returning id::text, project_id::text, request_text, attempts"
        )
        return ClaimedJob(row["id"], row["project_id"], row["request_text"], row["attempts"]) if row else None

    async def heartbeat(self, job_id: str) -> bool:
        """False when the job is no longer ours (reaped), so the caller can stop working on it."""
        tag = await self.pool.execute(
            "update wb_jobs set locked_at = now() where id = $1::uuid and status = 'running'", job_id
        )
        return str(tag).endswith(" 1")

    async def set_stage(self, job_id: str, stage: str) -> None:
        await self.pool.execute(
            "update wb_jobs set stage = $2, locked_at = now() where id = $1::uuid and status = 'running'",
            job_id, stage,
        )

    async def complete(self, job: ClaimedJob, version: dict[str, Any], project_name: str) -> bool:
        """Save the version and hand the job to the renderer. False if the job was reaped meanwhile."""
        async with self.pool.acquire() as conn, conn.transaction():
            handed_off = await conn.fetchval(
                # attempts restart at 0: the renderer's retry budget is its own, not what generation used.
                "update wb_jobs set stage = 'render', status = 'queued', locked_at = null, attempts = 0 "
                "where id = $1::uuid and status = 'running' returning 1",
                job.id,
            )
            if not handed_off:
                return False
            await conn.execute(
                "insert into wb_versions (project_id, job_id, brief, plan, content, review, tokens, score) "
                "values ($1::uuid, $2::uuid, $3::jsonb, $4::jsonb, $5::jsonb, $6::jsonb, $7::jsonb, $8)",
                job.project_id, job.id, _j(version["brief"]), _j(version["plan"]), _j(version["content"]),
                _j(version["review"]), _j(version["tokens"]), version["score"],
            )
            await conn.execute(
                "update wb_projects set name = $2 where id = $1::uuid",
                job.project_id, project_name[:120] or "Untitled site",
            )
        return True

    async def fail(self, job: ClaimedJob, code: str, detail: str, *, retryable: bool = False) -> str:
        """Requeue a retryable failure while attempts remain, otherwise fail for good. The quota slot is refunded by the
        wb_jobs_refund_on_failure trigger (0003), the same way for every failing process."""
        if retryable and job.attempts < MAX_ATTEMPTS:
            await self.pool.execute(
                "update wb_jobs set status = 'queued', stage = 'intake', locked_at = null "
                "where id = $1::uuid and status = 'running'",
                job.id,
            )
            return "requeued"
        await self.pool.execute(
            "update wb_jobs set status = 'failed', error_code = $2, error_detail = $3, locked_at = null "
            "where id = $1::uuid and status = 'running'",
            job.id, code, detail[:MAX_DETAIL_CHARS],
        )
        return "failed"

    async def reap(self) -> tuple[int, int]:
        """Take back running jobs whose worker stopped heartbeating. Returns (requeued, failed)."""
        async with self.pool.acquire() as conn, conn.transaction():
            requeued = await conn.fetch(
                "update wb_jobs set status = 'queued', locked_at = null, "
                "  stage = case when stage = 'render' then 'render' else 'intake' end "
                "where status = 'running' and locked_at < now() - interval '" + STALE_AFTER + "' and attempts < $1 "
                "returning id",
                MAX_ATTEMPTS,
            )
            dead = await conn.fetch(
                "update wb_jobs set status = 'failed', error_code = 'timeout', locked_at = null, "
                "  error_detail = 'The worker stopped responding twice.' "
                "where status = 'running' and locked_at < now() - interval '" + STALE_AFTER + "' and attempts >= $1 "
                "returning project_id::text",
                MAX_ATTEMPTS,
            )
        return len(requeued), len(dead)
