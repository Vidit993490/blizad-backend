"""'Try another look' (restyle): pure restyle, the shared service, and both routes. No network, no database, no LLM."""
from __future__ import annotations

import copy
import json
from typing import Any

import pytest
from fakes import fake_brief, fake_content, fake_plan
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.auth import User, current_user
from app.core.config import Settings, get_settings
from app.jobs.store import RestyleLimitExceeded
from app.pipeline import copywriter, design_director, director_v2, intake, reviewer
from app.pipeline import llm as llm_module
from app.pipeline.director_v2 import run_design_director_v2, validate_plan_v2
from app.pipeline.library import load_library, load_library_v2, load_v2
from app.pipeline.restyle import NotRestylable, restyle_version
from app.pipeline.schemas import Brief, Plan, validate_content
from app.routers import generations, guest

V2, LIB = load_v2(), load_library_v2()
OWNER = "99999999-9999-9999-9999-999999999999"
USER = "77777777-7777-7777-7777-777777777777"
SOURCE_JOB = "44444444-4444-4444-4444-444444444444"
SETTINGS = Settings(_env_file=None, guest_owner_id=OWNER, guest_ip_salt=SecretStr("salt"), turnstile_secret=SecretStr("secret"))
ART = {"reasoning": "calm", "nav_cta_label": "Shop now", "style_fit": [
    {"style": "quiet-luxe", "fit": 0.9}, {"style": "organic", "fit": 0.8}, {"style": "editorial-journal", "fit": 0.7}, {"style": "romance", "fit": 0.4}],
    "sections": [{"key": "about", "schema": "ABOUT-01"}, {"key": "collection", "schema": "SERVICES-03"}, {"key": "work", "schema": "WORK-01"},
                 {"key": "reviews", "schema": "TESTI-01"}, {"key": "faq", "schema": "FAQ-01"}, {"key": "cta", "schema": "CTA-02", "surface": "accent"}]}


class ArtLLM:
    def complete_json(self, **_kw: Any) -> str:
        return json.dumps(ART)


def v2_version(name: str = "Cotton Home", salt: str = "s0") -> dict[str, Any]:
    brief = Brief.model_validate(fake_brief(industry="ecommerce_dtc", business_name=name, one_liner="Soft cotton bedsheets"))
    plan, _, _, _ = run_design_director_v2(ArtLLM(), LIB, V2, brief, salt=salt)  # type: ignore[arg-type]
    return {"project_id": "p1", "request_text": "Soft cotton bedsheets online", "score": 84, "brief": brief.model_dump(mode="json"),
            "plan": plan.model_dump(mode="json"), "content": fake_content(plan, LIB)}


def v1_version() -> dict[str, Any]:
    lib1 = load_library()
    b = Brief.model_validate(fake_brief(industry="agency_branding", provided_content={"clients": ["Acme"]}))
    plan = Plan.model_validate(fake_plan(b, lib1, "G_EDITORIAL_LIGHT"))
    return {"project_id": "p1", "request_text": "A studio in Pune for founders", "score": 80, "brief": b.model_dump(mode="json"),
            "plan": plan.model_dump(mode="json"), "content": fake_content(plan, lib1)}


V2_SOURCE, V1_SOURCE = v2_version(), v1_version()  # built before the no-LLM guard below is installed


def source(v: dict[str, Any] = V2_SOURCE) -> dict[str, Any]:
    return copy.deepcopy(v)


@pytest.fixture(autouse=True)
def no_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    """Restyling must never reach a model: every stage's call_json (each imports it by name) fails the test."""
    def boom(*_a: Any, **_k: Any) -> Any:
        raise AssertionError("restyle made an LLM call")
    monkeypatch.setattr(llm_module, "call_json", boom)
    for mod in (copywriter, design_director, director_v2, intake, reviewer):
        monkeypatch.setattr(mod, "call_json", boom)


# ---- pure restyle --------------------------------------------------------------------------------------------------

def test_five_restyles_change_the_look_and_keep_the_content_valid() -> None:
    src = source()
    before = copy.deepcopy(src)
    looks = []
    for i in range(5):
        plan_json, tokens = restyle_version(src, V2, LIB, salt=f"r{i}", recent=[p for p, _ in looks])
        plan = Plan.model_validate(plan_json)
        assert validate_plan_v2(plan, V2) == []
        assert validate_content(plan, src["content"], LIB)[1] == []
        assert {"bg", "fg", "accent", "r-lg"} <= set(tokens["tokens"]) and tokens["seed"] == 0
        looks.append((plan_json["style"], plan_json))
    assert src == before                                          # the source version is never mutated
    styles = [s for s, _ in looks]
    assert len({(s["style"], s["palette"], s["hero"]) for s in styles}) == 5
    assert all(s != src["plan"]["style"] for s in styles)
    assert all(s["style"] != src["plan"]["style"]["style"] for s in styles)  # every click is a different family
    assert len({s["nav"] for s in styles} | {s["footer"] for s in styles}) >= 3  # chrome changes too, not just colours
    for _, p in looks:                                             # same story: same section keys in the same order
        assert [s["key"] for s in p["pages"][0]["sections"]] == [s["key"] for s in src["plan"]["pages"][0]["sections"]]


def test_v1_versions_are_not_restylable() -> None:
    with pytest.raises(NotRestylable):
        restyle_version(source(V1_SOURCE), V2, LIB, salt="x")


# ---- routes ----------------------------------------------------------------------------------------------------------

class FakeStore:
    """Guest + signed-in restyle surface. `buckets` mirrors wb_guest_usage; `build_used` is the build quota (never touched)."""

    def __init__(self, sources: dict[tuple[str, str, bool], dict[str, Any]]):
        self.sources, self.buckets, self.build_used = sources, {}, 0  # type: ignore[var-annotated]
        self.created: list[dict[str, Any]] = []

    async def get_restyle_source(self, owner: str, job_id: str, *, guest: bool) -> dict[str, Any] | None:
        return self.sources.get((owner, job_id, guest))

    async def recent_styles(self, _limit: int) -> list[dict[str, Any]]:
        return []

    async def create_restyle(self, source: dict[str, Any], plan: dict[str, Any], tokens: dict[str, Any], *, limits: list[tuple[str, int]]) -> str:
        if any(self.buckets.get(k, 0) >= n for k, n in limits):   # all-or-nothing, like the transaction
            raise RestyleLimitExceeded(next(k for k, n in limits if self.buckets.get(k, 0) >= n))
        for k, _ in limits:
            self.buckets[k] = self.buckets.get(k, 0) + 1
        self.created.append({"source": source, "plan": plan, "tokens": tokens, "limits": limits})
        return f"job-{len(self.created)}"


def guest_client(store: FakeStore, verified: bool = True) -> TestClient:
    async def verify(_t: str, _ip: str | None, _s: str) -> bool:
        return verified

    app = FastAPI()
    app.include_router(guest.router)
    app.dependency_overrides[guest.get_store] = lambda: store
    app.dependency_overrides[get_settings] = lambda: SETTINGS
    app.dependency_overrides[guest.get_verifier] = lambda: verify
    return TestClient(app)


URL = f"/v1/guest/generations/{SOURCE_JOB}/restyle"
TOKEN = {"turnstile_token": "tok"}


def test_guest_restyle_queues_a_render_with_the_same_content_and_restyle_buckets() -> None:
    src = source()
    store = FakeStore({(OWNER, SOURCE_JOB, True): src})
    r = guest_client(store).post(URL, json=TOKEN)
    assert r.status_code == 202 and r.json() == {"job_id": "job-1"}
    made = store.created[0]
    assert made["source"]["content"] == V2_SOURCE["content"]
    assert made["plan"]["style"] != V2_SOURCE["plan"]["style"] and made["plan"]["pages"] != V2_SOURCE["plan"]["pages"]
    keys = [k for k, _ in made["limits"]]
    assert keys[0].startswith("restyle:") and len(keys[0]) == len("restyle:") + 64 and keys[1] == "restyle:global"
    assert made["limits"][0][1] == 10 and made["limits"][1][1] == 500
    assert store.build_used == 0


def test_guest_restyle_limit_is_ten_per_ip_per_day() -> None:
    store = FakeStore({(OWNER, SOURCE_JOB, True): source()})
    c = guest_client(store)
    codes = [c.post(URL, json=TOKEN).status_code for _ in range(11)]
    assert codes == [202] * 10 + [429]
    assert c.post(URL, json=TOKEN).json()["detail"]["code"] == "restyle_limit"
    assert len(store.created) == 10 and store.build_used == 0


def test_guest_global_restyle_cap_reports_global_limit() -> None:
    store = FakeStore({(OWNER, SOURCE_JOB, True): source()})
    store.buckets["restyle:global"] = 500
    r = guest_client(store).post(URL, json=TOKEN)
    assert r.status_code == 429 and r.json()["detail"]["code"] == "global_limit" and store.created == []


def test_guest_restyle_needs_turnstile_and_a_finished_guest_job() -> None:
    store = FakeStore({(OWNER, SOURCE_JOB, True): source()})
    assert guest_client(store, verified=False).post(URL, json=TOKEN).status_code == 403
    assert guest_client(store).post(URL, json={}).status_code == 422
    other = "55555555-5555-5555-5555-555555555555"
    assert guest_client(store).post(f"/v1/guest/generations/{other}/restyle", json=TOKEN).status_code == 404
    assert guest_client(store).post("/v1/guest/generations/not-a-uuid/restyle", json=TOKEN).status_code == 404
    assert store.created == []


def test_guest_restyle_of_a_v1_site_is_409() -> None:
    store = FakeStore({(OWNER, SOURCE_JOB, True): source(V1_SOURCE)})
    r = guest_client(store).post(URL, json=TOKEN)
    assert r.status_code == 409 and r.json()["detail"]["code"] == "not_restylable" and store.created == []


def test_signed_in_restyle_is_owner_scoped_with_its_own_bucket() -> None:
    store = FakeStore({(USER, SOURCE_JOB, False): source()})
    app = FastAPI()
    app.include_router(generations.router)
    app.dependency_overrides[generations.get_store] = lambda: store
    app.dependency_overrides[get_settings] = lambda: SETTINGS
    app.dependency_overrides[current_user] = lambda: User(id=USER, email=None)
    c = TestClient(app)
    r = c.post(f"/v1/generations/{SOURCE_JOB}/restyle")
    assert r.status_code == 202 and store.created[0]["limits"] == [(f"restyle-user:{USER}", 20)]
    app.dependency_overrides[current_user] = lambda: User(id=OWNER, email=None)  # someone else: same 404 as missing
    assert c.post(f"/v1/generations/{SOURCE_JOB}/restyle").status_code == 404
