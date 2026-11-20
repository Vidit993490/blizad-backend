"""End-to-end check of the v2 director with a scripted LLM (no network, no cost).

Run from website-builder/:  api/.venv/Scripts/python.exe -m pytest -q design-library-v2/api/test_v2.py
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "api"), str(Path(__file__).resolve().parent), str(ROOT / "api" / "tests")]

import pytest  # noqa: E402

from app.pipeline.library import load_library  # noqa: E402
from app.pipeline.schemas import Brief, validate_content  # noqa: E402
from director_v2 import check_art, run_design_director_v2, validate_plan_v2  # noqa: E402
from fakes import fake_content  # noqa: E402
from style_dna import distance, load_v2, reskin  # noqa: E402

LIB1 = load_library()
V2 = load_v2(ROOT / "design-library-v2", LIB1.catalog)
LIB = dataclasses.replace(LIB1, catalog=V2.catalog, _schemas={})   # v1 Library over the merged catalog


class ScriptedLLM:
    def __init__(self, replies):
        self.replies, self.calls = list(replies), []

    def complete_json(self, *, stage, system, user, temperature):
        self.calls.append({"stage": stage, "system": system, "user": user})
        return json.dumps(self.replies.pop(0))


def brief(name, industry, one, p, tone, hints=()):
    e, l, pl, t, tr = p
    return Brief.model_validate({"business_name": name, "one_liner": one, "industry": industry, "audience": "customers", "primary_goal": "sales",
        "primary_cta": "Shop now", "personality": {"energy": e, "luxury": l, "playfulness": pl, "tech": t, "trust": tr},
        "tone_words": list(tone), "pages": ["home"], "style_hints": list(hints)})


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


@pytest.mark.parametrize("b", BRIEFS, ids=lambda b: b.business_name)
def test_plan_is_valid_and_content_validates(b):
    llm = ScriptedLLM([ART])
    plan, tokens, dna, _ = run_design_director_v2(llm, LIB, V2, b, salt="t1")
    assert validate_plan_v2(plan, V2) == []
    assert plan.pages[0].sections[0].id.startswith("HERO-")
    assert dna.style in {f["style"] for f in ART["style_fit"]} or dna.shortlist  # LLM taste respected (blended with code score)
    content = fake_content(plan, LIB)                       # schema-driven content, exactly what P3 must produce
    clean, problems = validate_content(plan, content, LIB)
    assert problems == [] and clean is not None
    for k in ("bg", "fg", "accent", "accent-fg", "r-lg", "border-w", "img-filter", "display-weight"):
        assert k in tokens
    # the prompt no longer carries the full catalog or the archetype matrix (cost)
    assert "TOP-3 BY INDUSTRY" not in llm.calls[0]["system"] and "HERO-08" not in llm.calls[0]["system"]


def test_same_llm_answer_still_gives_different_sites():
    """v1 failure mode: same answer in -> same site out. v2: salt + memory vary the look."""
    recent, rows = [], []
    for i in range(6):
        plan, _, dna, _ = run_design_director_v2(ScriptedLLM([ART]), LIB, V2, BRIEFS[0], salt=f"v{i}", recent=recent)
        recent.append(dna.to_json()); rows.append(dna.to_json())
    pairs = [distance(a, b) for i, a in enumerate(rows) for b in rows[i + 1:]]
    assert min(pairs) > 0.25, pairs
    assert len({r["hero"] for r in rows}) >= 3


def test_reskin_keeps_content_valid_without_llm():
    plan, _, dna, _ = run_design_director_v2(ScriptedLLM([ART]), LIB, V2, BRIEFS[1], salt="r0")
    content = fake_content(plan, LIB)
    new = reskin(dna, V2, BRIEFS[1], [{"key": s["key"], "schema": s["schema"]} for s in STORY], salt="r1")
    assert V2.schema_of(new.hero) == V2.schema_of(dna.hero)
    for key, lid in new.layouts.items():
        assert V2.schema_of(lid) == V2.schema_of(dna.layouts[key])
    plan2 = plan.model_copy(update={"nav": plan.nav.model_copy(update={"id": new.nav}), "footer": plan.footer.model_copy(update={"id": new.footer})})
    plan2.pages[0].sections[0].id = new.hero
    for s in plan2.pages[0].sections[1:]:
        s.id = new.layouts[s.key]
    _, problems = validate_content(plan2, content, LIB)       # same content, new layouts: still valid
    assert problems == []


def test_check_art_rejects_bad_story():
    bad = json.loads(json.dumps(ART))
    bad["sections"][1]["schema"] = "ABOUT-02"                 # ABOUT-01 then ABOUT-02 = same group back to back
    bad["sections"][-1]["schema"] = "FAQ-01"
    _, problems = check_art(bad, LIB, V2, BRIEFS[0])
    assert any("same group" in p for p in problems) and any("last section" in p for p in problems)
