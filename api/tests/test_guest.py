"""Public guest endpoints against an in-memory store. No network, no database."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings, get_settings
from app.jobs import runner
from app.jobs.store import IpLimitExceeded, QuotaExceeded
from app.pipeline.library import load_library
from app.pipeline.schemas import Brief, Plan
from app.routers import guest
from tests.fakes import ScriptedLLM, fake_brief, fake_content, fake_plan, flag_samples

MIGRATION = (Path(__file__).resolve().parents[2] / "supabase" / "migrations" / "0002_guest_usage.sql").read_text(encoding="utf-8")
OWNER = "99999999-9999-9999-9999-999999999999"
JOB = "33333333-3333-3333-3333-333333333333"
SETTINGS = Settings(
    _env_file=None,
    guest_owner_id=OWNER, guest_ip_salt=SecretStr("salt"), turnstile_secret=SecretStr("secret"),
    guest_daily_per_ip=2, guest_daily_global=3, guest_max_chars=100,
)
GOOD = {"request": "A boutique wedding photography studio in Chennai", "turnstile_token": "tok"}


class FakeGuestStore:
    def __init__(self) -> None:
        self.ip_used: dict[str, int] = {}
        self.global_used = 0
        self.created: list[dict[str, Any]] = []
        self.jobs: dict[str, dict[str, Any]] = {}

    async def create_guest_generation(self, owner: str, text: str, *, ip_hash: str, per_ip_limit: int, global_limit: int):
        if self.ip_used.get(ip_hash, 0) >= per_ip_limit:
            raise IpLimitExceeded
        if self.global_used >= global_limit:
            raise QuotaExceeded
        self.ip_used[ip_hash] = self.ip_used.get(ip_hash, 0) + 1
        self.global_used += 1
        self.created.append({"owner": owner, "text": text, "ip_hash": ip_hash})
        return "p1", JOB

    async def get_guest_job(self, owner: str, job_id: str):
        job = self.jobs.get(job_id)
        if job is None or owner != OWNER:
            return None
        return job if job["status"] == "succeeded" else {**job, "preview_url": None}


def make(settings: Settings = SETTINGS, verified: bool = True, store: FakeGuestStore | None = None):
    store = store or FakeGuestStore()
    seen: list[tuple[str, str | None, str]] = []

    async def verify(token: str, ip: str | None, secret: str) -> bool:
        seen.append((token, ip, secret))
        return verified

    app = FastAPI()
    app.include_router(guest.router)
    app.dependency_overrides[guest.get_store] = lambda: store
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[guest.get_verifier] = lambda: verify
    return TestClient(app), store, seen


def test_disabled_until_configured() -> None:
    client, store, _ = make(Settings(_env_file=None, guest_owner_id=OWNER))  # no salt or turnstile secret
    assert client.post("/v1/guest/generations", json=GOOD).status_code == 503
    assert client.get(f"/v1/guest/jobs/{JOB}").status_code == 503
    assert store.created == []


def test_create_returns_202_and_stores_only_a_hashed_ip() -> None:
    client, store, seen = make()
    r = client.post("/v1/guest/generations", json=GOOD)
    assert r.status_code == 202 and r.json() == {"project_id": "p1", "job_id": JOB}
    row = store.created[0]
    assert row["owner"] == OWNER and row["text"] == GOOD["request"]
    assert seen[0][0] == "tok" and seen[0][2] == "secret"
    ip = seen[0][1]
    assert ip and ip not in row["ip_hash"] and len(row["ip_hash"]) == 64  # hmac-sha256 hex, never the raw address


def test_failed_verification_is_403_and_spends_nothing() -> None:
    client, store, _ = make(verified=False)
    r = client.post("/v1/guest/generations", json=GOOD)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "verification_failed"
    assert store.created == [] and store.global_used == 0


def test_missing_token_and_bad_input_are_422() -> None:
    client, store, _ = make()
    assert client.post("/v1/guest/generations", json={"request": GOOD["request"]}).status_code == 422
    assert client.post("/v1/guest/generations", json={**GOOD, "request": "too short"}).status_code == 422
    assert client.post("/v1/guest/generations", json={**GOOD, "request": "x" * 101}).status_code == 422  # guest_max_chars=100
    assert client.post("/v1/guest/generations", json={**GOOD, "request": " " * 30}).status_code == 422
    assert store.created == []


def test_per_ip_cap_then_global_cap() -> None:
    client, store, _ = make()
    assert [client.post("/v1/guest/generations", json=GOOD).status_code for _ in range(2)] == [202, 202]
    r = client.post("/v1/guest/generations", json=GOOD)
    assert r.status_code == 429 and r.json()["detail"]["code"] == "ip_limit"
    store.ip_used.clear()  # a different visitor: the global cap (3) now bites after one more
    assert client.post("/v1/guest/generations", json=GOOD).status_code == 202
    store.ip_used.clear()
    r = client.post("/v1/guest/generations", json=GOOD)
    assert r.status_code == 429 and r.json()["detail"]["code"] == "global_limit"


def test_job_reads_expose_the_preview_only_when_succeeded() -> None:
    client, store, _ = make()
    store.jobs[JOB] = {"id": JOB, "status": "running", "stage": "copy", "error_code": None, "preview_url": "http://x/p/a/b/"}
    assert client.get(f"/v1/guest/jobs/{JOB}").json()["preview_url"] is None
    store.jobs[JOB]["status"] = "succeeded"
    assert client.get(f"/v1/guest/jobs/{JOB}").json()["preview_url"] == "http://x/p/a/b/"


def test_unknown_and_malformed_job_ids_are_404() -> None:
    client, _store, _ = make()
    assert client.get("/v1/guest/jobs/44444444-4444-4444-4444-444444444444").status_code == 404
    assert client.get("/v1/guest/jobs/not-a-uuid").status_code == 404


def _req(headers: dict[str, str], host: str = "10.0.0.9") -> Request:
    scope = {"type": "http", "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()], "client": (host, 1234)}
    return Request(scope)


def test_client_ip_trusts_only_as_many_forwarded_hops_as_we_run() -> None:
    spoofed = {"x-forwarded-for": "6.6.6.6, 203.0.113.7"}  # the left entry is client-supplied, the right one our proxy's
    assert guest.client_ip(_req(spoofed), 0) == "10.0.0.9"  # not behind a proxy: ignore the header entirely
    assert guest.client_ip(_req(spoofed), 1) == "203.0.113.7"
    assert guest.client_ip(_req({}), 1) == "10.0.0.9"  # header missing: fall back to the socket


def test_worker_always_plans_a_single_page(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.core.config import Settings

    monkeypatch.setattr(runner, "get_settings", lambda: Settings(style_engine="v1"))  # v1 plan script; v2: test_style_dna
    lib = load_library()
    b = fake_brief(industry="agency_branding", pages=["home", "services", "contact"], provided_content={"clients": ["Acme"]})
    plan_dict = fake_plan(Brief.model_validate(b), lib, "G_EDITORIAL_LIGHT")
    plan = Plan.model_validate(plan_dict)
    llm = ScriptedLLM(
        intake=[b], plan=[plan_dict], copy=[flag_samples(fake_content(plan, lib), plan)],
        review=[{"score": 92, "issues": [], "verdict": "ship"}],
    )
    site = runner.generate_single_page(llm, "request", lambda _s: None)
    assert site.brief.pages == ["home"] and len(site.plan.pages) == 1


@pytest.mark.parametrize(
    "needle",
    ["create table wb_guest_usage", "enable row level security", "add column guest_ip_hash text", "create function wb_take_guest_quota"],
)
def test_migration_defines_the_guest_objects(needle: str) -> None:
    assert needle in MIGRATION


def test_migration_locks_the_guest_function_and_table_down() -> None:
    assert "revoke all on function wb_take_guest_quota(text, int) from public, anon, authenticated" in MIGRATION
    assert "create policy" not in MIGRATION  # no policy = nobody but the service role can read hashed IPs
    assert "wb_renderer" not in MIGRATION


REFUND = (Path(__file__).resolve().parents[2] / "supabase" / "migrations" / "0003_refund_on_failure.sql").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "needle",
    [
        "security definer set search_path = public",
        "after update of status on wb_jobs",
        "new.status = 'failed' and old.status is distinct from 'failed'",
        "revoke all on function wb_refund_failed_job() from public, anon, authenticated",
        "p.created_at::date",
    ],
)
def test_refund_migration_is_a_locked_down_single_shot_trigger(needle: str) -> None:
    assert needle in REFUND


def test_python_no_longer_refunds_so_a_failure_is_never_refunded_twice() -> None:
    source = (Path(__file__).resolve().parents[1] / "app" / "jobs" / "store.py").read_text(encoding="utf-8")
    assert "def _refund" not in source and "self._refund" not in source and "update wb_usage" not in source
