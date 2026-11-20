"""Worker runner and generation routes against in-memory fakes. No network, no database."""
from __future__ import annotations

import asyncio
import re
import time
from pathlib import Path
from typing import Any, ClassVar

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core import auth
from app.core.config import Settings, get_settings
from app.jobs import runner
from app.jobs.store import MAX_ATTEMPTS, ClaimedJob, JobStore, QuotaExceeded
from app.pipeline.library import load_library
from app.pipeline.llm import LLMUnavailable, StageError
from app.pipeline.orchestrator import generate_site
from app.pipeline.schemas import Brief, Plan
from app.routers import generations
from tests.fakes import ScriptedLLM, fake_brief, fake_content, fake_plan, flag_samples

LIB = load_library()
SQL = (Path(__file__).resolve().parents[2] / "supabase" / "migrations" / "0001_init.sql").read_text(encoding="utf-8")
JOB = ClaimedJob(id="j1", project_id="p1", request_text="a studio in pune", attempts=1)


class FakeStore:
    """Records what the runner asked the store to do."""

    def __init__(self, complete_ok: bool = True, heartbeat_ok: bool = True) -> None:
        self.heartbeat_ok = heartbeat_ok
        self.stages: list[str] = []
        self.completed: list[tuple[dict[str, Any], str]] = []
        self.failures: list[tuple[str, str, bool]] = []
        self.heartbeats = 0
        self.complete_ok = complete_ok

    async def set_stage(self, _job_id: str, stage: str) -> None:
        self.stages.append(stage)

    async def recent_styles(self, _limit: int) -> list[dict[str, Any]]:
        return []

    async def heartbeat(self, _job_id: str) -> bool:
        self.heartbeats += 1
        return self.heartbeat_ok

    async def complete(self, _job: ClaimedJob, version: dict[str, Any], name: str) -> bool:
        self.completed.append((version, name))
        return self.complete_ok

    async def fail(self, job: ClaimedJob, code: str, detail: str, *, retryable: bool = False) -> str:
        self.failures.append((code, detail, retryable))
        return "requeued" if retryable and job.attempts < MAX_ATTEMPTS else "failed"


class FakeLLM:
    usage: ClassVar[list[Any]] = []
    model = "fake"


@pytest.fixture(autouse=True)
def _no_usage_db(monkeypatch: pytest.MonkeyPatch) -> None:
    async def record(*_a: Any, **_k: Any) -> int:
        return 0

    monkeypatch.setattr(runner, "record_usage", record)


def good_llm() -> ScriptedLLM:
    brief = Brief.model_validate(fake_brief(industry="agency_branding", provided_content={"clients": ["Acme"]}))
    plan = fake_plan(brief, LIB, "G_EDITORIAL_LIGHT")
    parsed = Plan.model_validate(plan)
    content = flag_samples(fake_content(parsed, LIB), parsed)
    return ScriptedLLM(
        intake=[brief.model_dump(mode="json")], plan=[plan], copy=[content],
        review=[{"score": 90, "issues": [], "verdict": "ship"}],
    )


def run(store: FakeStore, generate: Any, **kw: Any) -> str:
    return asyncio.run(runner.run_job(store, None, JOB, FakeLLM, generate, **kw))  # type: ignore[arg-type]


def test_successful_job_hands_off_with_a_full_version() -> None:
    store = FakeStore()
    result = asyncio.run(
        runner.run_job(store, None, JOB, good_llm, lambda llm, req, on_stage, **_: generate_site(llm, req, lib=LIB, on_stage=on_stage))  # type: ignore[arg-type]
    )
    assert result == "handed_off"
    version, name = store.completed[0]
    assert set(version) == {"brief", "plan", "content", "review", "tokens", "score"}
    assert version["score"] == 90 and name == "Northline Studio"
    assert store.stages[:2] == ["intake", "plan"] and store.failures == []


@pytest.mark.parametrize(
    ("error", "code", "retryable"),
    [
        (StageError("llm_invalid", "copy", ["bad"]), "llm_invalid", False),
        (StageError("quality_failed", "review", ["score 40"]), "quality_failed", False),
        (LLMUnavailable("down"), "llm_unavailable", True),
        (RuntimeError("secret internal detail"), "build_failed", True),
    ],
)
def test_failures_map_to_codes_and_retry_only_transient_ones(error: Exception, code: str, retryable: bool) -> None:
    def boom(*_a: Any, **_k: Any) -> Any:
        raise error

    store = FakeStore()
    run(store, boom)
    assert store.failures[0][0] == code and store.failures[0][2] is retryable
    assert "secret internal detail" not in store.failures[0][1]  # raw exceptions never reach the user-visible field


def test_slow_generation_times_out() -> None:
    def slow(*_a: Any, **_k: Any) -> Any:
        time.sleep(0.5)

    store = FakeStore()
    run(store, slow, timeout=0.05)
    assert store.failures[0][0] == "timeout" and store.failures[0][2] is False


def test_heartbeats_while_generating() -> None:
    def slowish(*_a: Any, **_k: Any) -> Any:
        time.sleep(0.15)
        raise StageError("llm_invalid", "copy", ["x"])

    store = FakeStore()
    run(store, slowish, heartbeat_every=0.03)
    assert store.heartbeats >= 2


def test_job_reaped_mid_run_reports_lost_and_does_not_fail_it() -> None:
    store = FakeStore(complete_ok=False)
    result = asyncio.run(
        runner.run_job(store, None, JOB, good_llm, lambda llm, req, on_stage, **_: generate_site(llm, req, lib=LIB, on_stage=on_stage))  # type: ignore[arg-type]
    )
    assert result == "lost" and store.failures == []


class CountingLLM:
    """Stands in for the model client: counts calls so a test can prove an abandoned job stops spending."""

    usage: ClassVar[list[Any]] = []
    model = "fake"

    def __init__(self) -> None:
        self.calls = 0

    def complete_json(self, **_kw: Any) -> str:
        self.calls += 1
        time.sleep(0.05)
        return "{}"


def looping_generate(llm: Any, _request: str, **_kw: Any) -> Any:
    """Calls the model forever, like a runaway pipeline; only a refusal from the LLM wrapper ends it."""
    while True:
        llm.complete_json(stage="copy", system="", user="", temperature=0.5)


def test_reaped_job_is_abandoned_and_stops_calling_the_model() -> None:
    store, llm = FakeStore(heartbeat_ok=False), CountingLLM()
    result = asyncio.run(
        runner.run_job(store, None, JOB, lambda: llm, looping_generate, timeout=5, heartbeat_every=0.03)  # type: ignore[arg-type]
    )
    assert result == "lost" and store.failures == [] and store.completed == []
    calls_at_return = llm.calls
    time.sleep(0.3)  # the thread must have stopped, not just been forgotten
    assert llm.calls <= calls_at_return + 1


def test_timed_out_job_stops_calling_the_model() -> None:
    store, llm = FakeStore(), CountingLLM()
    result = asyncio.run(
        runner.run_job(store, None, JOB, lambda: llm, looping_generate, timeout=0.1)  # type: ignore[arg-type]
    )
    assert result == "failed" and store.failures[0][0] == "timeout"
    calls_at_return = llm.calls
    time.sleep(0.3)
    assert llm.calls <= calls_at_return + 1


# ---- routes -----------------------------------------------------------------------------------------------------

SETTINGS = Settings(_env_file=None, supabase_url="https://example.supabase.co", daily_generation_quota=2)
KEY = ec.generate_private_key(ec.SECP256R1())
UUID_A = "11111111-1111-1111-1111-111111111111"


def token(sub: str = "user-1") -> dict[str, str]:
    claims = {"sub": sub, "aud": "authenticated", "iss": SETTINGS.jwt_issuer, "exp": int(time.time()) + 600}
    return {"Authorization": "Bearer " + jwt.encode(claims, KEY, algorithm="ES256")}


class RouteStore:
    def __init__(self) -> None:
        self.created: list[tuple[str, str, int]] = []
        self.quota_left = 1
        self.jobs = {UUID_A: {"id": UUID_A, "owner": "user-1", "status": "queued", "stage": "intake"}}

    async def create_generation(self, owner: str, text: str, limit: int) -> tuple[str, str]:
        if self.quota_left <= 0:
            raise QuotaExceeded
        self.quota_left -= 1
        self.created.append((owner, text, limit))
        return "proj-1", "job-1"

    async def get_job(self, owner: str, job_id: str) -> dict[str, Any] | None:
        job = self.jobs.get(job_id)
        return job if job and job["owner"] == owner else None

    async def list_projects(self, owner: str) -> list[dict[str, Any]]:
        return [{"id": "proj-1", "name": owner}]

    async def get_project(self, owner: str, project_id: str) -> dict[str, Any] | None:
        return {"id": project_id} if owner == "user-1" else None


def client(monkeypatch: pytest.MonkeyPatch, store: RouteStore) -> TestClient:
    monkeypatch.setattr(auth, "_jwks_client", lambda _u: type("C", (), {
        "get_signing_key_from_jwt": staticmethod(lambda _t: type("K", (), {"key": KEY.public_key()})())})())
    app = FastAPI()
    app.dependency_overrides[get_settings] = lambda: SETTINGS
    app.dependency_overrides[generations.get_store] = lambda: store
    app.include_router(generations.router)
    return TestClient(app)


def test_routes_require_a_token(monkeypatch: pytest.MonkeyPatch) -> None:
    c = client(monkeypatch, RouteStore())
    assert c.post("/v1/generations", json={"request": "a studio in pune"}).status_code == 401
    assert c.get("/v1/projects").status_code == 401
    assert c.get(f"/v1/jobs/{UUID_A}").status_code == 401


def test_create_generation_queues_and_uses_the_configured_quota(monkeypatch: pytest.MonkeyPatch) -> None:
    store = RouteStore()
    r = client(monkeypatch, store).post("/v1/generations", json={"request": "  a studio in pune  "}, headers=token())
    assert r.status_code == 202 and r.json() == {"project_id": "proj-1", "job_id": "job-1"}
    assert store.created == [("user-1", "a studio in pune", 2)]


@pytest.mark.parametrize("body", [{"request": "short"}, {"request": "   short   "}, {"request": "x" * 4001}, {}])
def test_bad_request_text_is_rejected(monkeypatch: pytest.MonkeyPatch, body: dict[str, Any]) -> None:
    store = RouteStore()
    assert client(monkeypatch, store).post("/v1/generations", json=body, headers=token()).status_code == 422
    assert store.created == []


def test_quota_exhausted_returns_429(monkeypatch: pytest.MonkeyPatch) -> None:
    store = RouteStore()
    store.quota_left = 0
    r = client(monkeypatch, store).post("/v1/generations", json={"request": "a studio in pune"}, headers=token())
    assert r.status_code == 429


def test_someone_elses_job_and_a_malformed_id_are_both_404(monkeypatch: pytest.MonkeyPatch) -> None:
    c = client(monkeypatch, RouteStore())
    assert c.get(f"/v1/jobs/{UUID_A}", headers=token("user-1")).status_code == 200
    assert c.get(f"/v1/jobs/{UUID_A}", headers=token("user-2")).status_code == 404
    assert c.get("/v1/jobs/not-a-uuid", headers=token()).status_code == 404
    assert c.get("/v1/projects/not-a-uuid", headers=token()).status_code == 404


# ---- SQL stays inside the jobs contract --------------------------------------------------------------------------


def _store_sql() -> str:
    return (Path(runner.__file__).parent / "store.py").read_text(encoding="utf-8")


def test_store_only_writes_contract_values() -> None:
    src = _store_sql()
    for stage in re.findall(r"stage = '(\w+)'", src):
        assert stage in {"intake", "plan", "copy", "review", "render"}
    for status in re.findall(r"status = '(\w+)'", src):
        assert status in {"queued", "running", "succeeded", "failed"}
    assert "error_code = 'timeout'" in src


def test_store_columns_exist_in_the_migration() -> None:
    src = _store_sql()
    for col in ("locked_at", "attempts", "error_code", "error_detail", "request_text", "preview_url", "score"):
        assert col in src and col in SQL, col
    assert "wb_take_quota" in src and "create function wb_take_quota" in SQL


def test_worker_job_updates_are_guarded_by_running_status() -> None:
    """Every UPDATE of wb_jobs except the claim and the reaper must be guarded, so a reaped job is never overwritten."""
    src = _store_sql()
    methods = {m.group(1): m.group(0) for m in re.finditer(r"async def (\w+)\(.*?(?=\n    (?:async )?def |\n    @|\Z)", src, re.DOTALL)}
    for name in ("heartbeat", "set_stage", "complete", "fail"):
        body = methods[name]
        assert "update wb_jobs" in body, name
        assert "status = 'running'" in body, name


def test_jobstore_is_constructed_from_a_pool() -> None:
    pool = object()
    assert JobStore(pool).pool is pool  # type: ignore[arg-type]


def test_version_tokens_keep_the_shape_the_renderer_reads() -> None:
    """The Node renderer reads wb_versions.tokens.tokens as the CSS map (renderer/render/build.js). Changing this shape
    breaks every build, as the first real run showed, so pin it here."""
    b = fake_brief(industry="agency_branding", provided_content={"clients": ["Acme"]})
    plan_dict = fake_plan(Brief.model_validate(b), LIB, "G_EDITORIAL_LIGHT")
    plan = Plan.model_validate(plan_dict)
    llm = ScriptedLLM(
        intake=[b], plan=[plan_dict], copy=[flag_samples(fake_content(plan, LIB), plan)],
        review=[{"score": 92, "issues": [], "verdict": "ship"}],
    )
    tokens = runner.version_payload(generate_site(llm, "request", lib=LIB))["tokens"]
    assert set(tokens) == {"tokens", "theme", "seed", "notes"}
    assert tokens["tokens"] and all(isinstance(v, str) for v in tokens["tokens"].values())
