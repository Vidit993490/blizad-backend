"""Style DNA v2 (design-library-v2): director, sampler, reskin, pipeline wiring. Scripted LLM only, no network."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import pytest
from fakes import ScriptedLLM, fake_brief, fake_content, flag_samples

from app.core.config import Settings
from app.jobs import runner
from app.pipeline.director_v2 import check_art, run_design_director_v2, validate_plan_v2
from app.pipeline.library import LIBRARY_DIR, load_library, load_library_v2, load_v2
from app.pipeline.orchestrator import generate_site
from app.pipeline.schemas import Brief, validate_content
from app.pipeline.style_dna import DNA, distance, reskin

V2 = load_v2()
LIB = load_library_v2()
SOURCE = Path(__file__).resolve().parents[2] / "design-library-v2"


class ArtLLM:
    """Answers only the P2v2 call, with a fixed art direction."""

    def __init__(self, replies: list[Any]):
        self.replies, self.calls = list(replies), []  # type: list[Any], list[dict[str, Any]]

    def complete_json(self, *, stage: str, system: str, user: str, temperature: float) -> str:
        self.calls.append({"stage": stage, "system": system, "user": user})
        return json.dumps(self.replies.pop(0))


def brief(name: str, industry: str, one: str, p: tuple[int, int, int, int, int], tone: list[str]) -> Brief:
    e, lux, pl, t, tr = p
    return Brief.model_validate({"business_name": name, "one_liner": one, "industry": industry, "audience": "customers", "primary_goal": "sales",
        "primary_cta": "Shop now", "personality": {"energy": e, "luxury": lux, "playfulness": pl, "tech": t, "trust": tr},
        "tone_words": tone, "pages": ["home"], "style_hints": []})


STORY = [{"key": "about", "schema": "ABOUT-01", "surface": "base", "intent": "Why us"},
         {"key": "collection", "schema": "SERVICES-03", "surface": "base", "intent": "Browse"},
         {"key": "work", "schema": "WORK-01", "surface": "elevated", "intent": "Proof"},
         {"key": "reviews", "schema": "TESTI-01", "surface": "base", "intent": "Trust"},
         {"key": "faq", "schema": "FAQ-01", "surface": "base", "intent": "Objections"},
         {"key": "cta", "schema": "CTA-02", "surface": "accent", "intent": "Act now"}]
ART = {"reasoning": "calm tactile brand", "nav_cta_label": "Shop now", "sections": STORY,
       "style_fit": [{"style": "quiet-luxe", "fit": 0.9}, {"style": "organic", "fit": 0.8}, {"style": "editorial-journal", "fit": 0.7}, {"style": "romance", "fit": 0.4}]}

BRIEFS = [brief("Cotton Home", "ecommerce_dtc", "Soft cotton bedsheets", (2, 3, 2, 1, 3), ["soft", "warm"]),
          brief("Chennai Wedding Studio", "photo_film", "Wedding photography", (3, 4, 2, 2, 3), ["romantic", "cinematic"]),
          brief("Aesthetica Shop", "ecommerce_dtc", "On-trend fashion", (3, 3, 3, 1, 2), ["stylish"])]


# ---- director (ported from design-library-v2/api/test_v2.py) ------------------------------------------------------

@pytest.mark.parametrize("b", BRIEFS, ids=lambda b: b.business_name)
def test_plan_is_valid_and_content_validates(b: Brief) -> None:
    llm = ArtLLM([ART])
    plan, tokens, dna, _ = run_design_director_v2(llm, LIB, V2, b, salt="t1")  # type: ignore[arg-type]
    assert validate_plan_v2(plan, V2) == []
    assert plan.pages[0].sections[0].id.startswith("HERO-")
    assert plan.style is not None and plan.style["style"] == dna.style
    content = fake_content(plan, LIB)
    clean, problems = validate_content(plan, content, LIB)
    assert problems == [] and clean is not None
    for k in ("bg", "fg", "accent", "accent-fg", "r-lg", "border-w", "img-filter", "display-weight"):
        assert k in tokens
    # the prompt no longer carries the archetype matrix or the full catalog (cost), nor the v2 layout ids (code owns those)
    system = llm.calls[0]["system"]
    assert "TOP-3 BY INDUSTRY" not in system and "HERO-08" not in system


def test_same_llm_answer_still_gives_different_sites() -> None:
    """v1 failure mode: same answer in -> same site out. v2: salt + memory vary the look."""
    recent: list[dict[str, Any]] = []
    for i in range(6):
        _, _, dna, _ = run_design_director_v2(ArtLLM([ART]), LIB, V2, BRIEFS[0], salt=f"v{i}", recent=recent)  # type: ignore[arg-type]
        recent.append(dna.to_json())
    pairs = [distance(a, b) for i, a in enumerate(recent) for b in recent[i + 1:]]
    assert min(pairs) > 0.25, pairs
    assert len({r["hero"] for r in recent}) >= 3


def test_reskin_keeps_content_valid_without_llm() -> None:
    plan, _, dna, _ = run_design_director_v2(ArtLLM([ART]), LIB, V2, BRIEFS[1], salt="r0")  # type: ignore[arg-type]
    content = fake_content(plan, LIB)
    new = reskin(dna, V2, BRIEFS[1], [{"key": s["key"], "schema": s["schema"]} for s in STORY], salt="r1")
    assert V2.schema_of(new.hero) == V2.schema_of(dna.hero)
    for key, lid in new.layouts.items():
        assert V2.schema_of(lid) == V2.schema_of(dna.layouts[key])
    plan2 = plan.model_copy(deep=True, update={"nav": plan.nav.model_copy(update={"id": new.nav}), "footer": plan.footer.model_copy(update={"id": new.footer})})
    plan2.pages[0].sections[0].id = new.hero
    for s in plan2.pages[0].sections[1:]:
        s.id = new.layouts[s.key]
    _, problems = validate_content(plan2, content, LIB)
    assert problems == []


def test_check_art_rejects_bad_story() -> None:
    bad = json.loads(json.dumps(ART))
    bad["sections"][1]["schema"] = "ABOUT-02"                 # ABOUT-01 then ABOUT-02 = same group back to back
    bad["sections"][-1]["schema"] = "FAQ-01"
    _, problems = check_art(bad, LIB, V2, BRIEFS[0])
    assert any("same group" in p for p in problems) and any("last section" in p for p in problems)


# ---- integration ---------------------------------------------------------------------------------------------------

def test_copywriter_sees_real_fields_for_every_v2_layout() -> None:
    """Live-run regression: v2 props say only 'same as X'; P3 must get X's fields or it invents them (llm_invalid)."""
    from app.pipeline import context

    for entry_id, entry in LIB.catalog.items():
        props = context.resolved_props(LIB, entry_id)
        assert not props.startswith("same as"), entry_id
        if entry.get("v2"):
            assert props == LIB.catalog[entry["schema"]]["props"], entry_id


def test_dna_round_trips_through_json() -> None:
    _, _, dna, _ = run_design_director_v2(ArtLLM([ART]), LIB, V2, BRIEFS[2], salt="rt")  # type: ignore[arg-type]
    stored = json.loads(json.dumps(dna.to_json()))           # what wb_versions.plan.style holds
    assert stored["version"] == 2 and isinstance(stored["shortlist"][0], list)
    assert DNA.from_json(stored) == dna


def _v2_llm(b: dict[str, Any], salt: str) -> ScriptedLLM:
    """Full-pipeline script: P2 is deterministic for (brief, salt), so the expected plan can be computed up front."""
    plan, _, _, _ = run_design_director_v2(ArtLLM([ART]), LIB, V2, Brief.model_validate(b), salt=salt)  # type: ignore[arg-type]
    return ScriptedLLM(intake=[b], plan=[ART], copy=[flag_samples(fake_content(plan, LIB), plan)],
                       review=[{"score": 91, "issues": [], "verdict": "ship"}])


def test_pipeline_v2_stores_the_dna_and_v2_tokens() -> None:
    b = fake_brief(industry="ecommerce_dtc", business_name="Cotton Home", one_liner="Soft cotton bedsheets")
    site = generate_site(_v2_llm(b, "job-1"), "request", v2=V2, salt="job-1", single_page=True)  # type: ignore[arg-type]
    payload = runner.version_payload(site)
    assert payload["plan"]["style"]["version"] == 2
    assert payload["plan"]["nav"]["id"] == payload["plan"]["style"]["nav"]
    assert "r-lg" in payload["tokens"]["tokens"] and payload["tokens"]["seed"] == 0
    assert validate_plan_v2(site.plan, V2) == []


def test_v2_is_the_default_engine() -> None:
    assert Settings.model_fields["style_engine"].default == "v2"


def test_worker_on_v2_plans_one_page(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "get_settings", lambda: Settings(style_engine="v2"))
    b = fake_brief(industry="ecommerce_dtc", business_name="Cotton Home", pages=["home", "shop", "contact"])
    one_page = {**b, "pages": ["home"]}  # the worker forces one page before P2, so P2 sees the one-page brief
    site = runner.generate_single_page(_v2_llm(one_page, "job-9"), "request", lambda _s: None, salt="job-9")
    assert site.plan.style is not None and site.brief.pages == ["home"] and len(site.plan.pages) == 1


def test_pipeline_without_v2_is_the_v1_path() -> None:
    from fakes import fake_plan

    from app.pipeline.schemas import Plan

    lib1 = load_library()
    b = fake_brief(industry="agency_branding", provided_content={"clients": ["Acme"]})
    plan_dict = fake_plan(Brief.model_validate(b), lib1, "G_EDITORIAL_LIGHT")
    plan = Plan.model_validate(plan_dict)
    llm = ScriptedLLM(intake=[b], plan=[plan_dict], copy=[flag_samples(fake_content(plan, lib1), plan)],
                      review=[{"score": 92, "issues": [], "verdict": "ship"}])
    site = generate_site(llm, "request", lib=lib1)  # type: ignore[arg-type]
    assert site.plan.style is None
    assert "TOP-3 BY INDUSTRY" in next(c["system"] for c in llm.calls if c["stage"] == "plan")  # the v1 P2 prompt


def test_v1_library_never_offers_v2_ids() -> None:
    """The v1 prompt lists lib.catalog; v2 ids there would be picked and then rejected by v1's archetype rules."""
    assert not any(e.get("v2") for e in load_library().catalog.values())
    assert sum(1 for e in LIB.catalog.values() if e.get("v2")) == 52


def test_recent_styles_failure_never_fails_the_build() -> None:
    class Broken:
        async def recent_styles(self, _limit: int) -> list[dict[str, Any]]:
            raise ConnectionError("db blip")

    assert asyncio.run(runner._recent_styles(Broken())) == []  # type: ignore[arg-type]


@pytest.mark.parametrize("name", ["catalog-v2.json", "styles.json", "palettes.json", "typepairs.json", "presets.json", "voices.json"])
def test_api_library_matches_design_library_v2(name: str) -> None:
    """api/app/library holds copies; design-library-v2/library is the source (its build scripts write there)."""
    src = SOURCE / "library" / name
    assert json.loads((LIBRARY_DIR / name).read_text(encoding="utf-8")) == json.loads(src.read_text(encoding="utf-8")), \
        f"re-copy design-library-v2/library/{name} to api/app/library/"


def test_api_prompt_matches_design_library_v2() -> None:
    norm = lambda p: p.read_text(encoding="utf-8").replace("\r\n", "\n").strip()
    assert norm(LIBRARY_DIR / "prompts" / "p2v2.txt") == norm(SOURCE / "api" / "prompts" / "p2v2.txt")
