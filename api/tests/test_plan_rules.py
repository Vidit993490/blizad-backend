"""validate_plan must reject each rule violation on its own. The recipe sweep in test_pipeline only proves
good plans pass; these prove bad plans fail, so a rule can't be silently disabled."""
import copy

import pytest

from app.pipeline.library import load_library
from app.pipeline.plan_rules import validate_plan
from app.pipeline.schemas import Brief, Plan
from tests.fakes import fake_brief, fake_plan

LIB = load_library()
BRIEF = Brief.model_validate(fake_brief(industry="agency_branding"))
BASE = fake_plan(BRIEF, LIB, "G_EDITORIAL_LIGHT")


def violations(mutate):
    data = copy.deepcopy(BASE)
    mutate(data)
    return validate_plan(Plan.model_validate(data), LIB)


def sections(data):
    return data["pages"][0]["sections"]


def test_base_plan_is_clean():
    assert validate_plan(Plan.model_validate(BASE), LIB) == []


def test_same_family_back_to_back_is_rejected():
    def mutate(d):
        s = sections(d)
        s.insert(2, {**s[1], "key": "twin"})

    assert any("repeats family" in v for v in violations(mutate))


def test_two_inverse_sections_are_rejected():
    def mutate(d):
        for s in sections(d)[1:3]:
            s["surface"] = "inverse"

    assert any("inverse sections" in v for v in violations(mutate))


def test_two_accent_sections_are_rejected():
    def mutate(d):
        for s in sections(d)[1:3]:
            s["surface"] = "accent"

    assert any("accent sections" in v for v in violations(mutate))


def test_page_must_open_with_a_hero():
    def mutate(d):
        s = sections(d)
        s[0], s[1] = s[1], s[0]

    assert any("first section must be a hero" in v for v in violations(mutate))


def test_unknown_id_is_rejected():
    assert any("unknown id" in v for v in violations(lambda d: sections(d)[1].update(id="NOPE-99")))


def test_section_not_allowed_for_archetype_is_rejected():
    # SERVICES-03 allows B,C,D,E,G (so G passes); LOGOS-01 allows all. WORK-02 excludes E and H, pick one G excludes.
    not_for_g = next(i for i, e in LIB.catalog.items() if "G_EDITORIAL_LIGHT" not in e["archetypes"] and e["family"] not in ("nav", "footer", "hero"))
    assert any("not allowed for G_EDITORIAL_LIGHT" in v for v in violations(lambda d: sections(d)[2].update(id=not_for_g)))


def test_hero_outside_archetype_hero_list_is_rejected():
    assert any("hero list" in v for v in violations(lambda d: sections(d)[0].update(id="HERO-07")))


@pytest.mark.parametrize("slot, bad_id", [("nav", "NAV-05"), ("footer", "FOOTER-05")])
def test_chrome_not_allowed_for_archetype_is_rejected(slot, bad_id):
    assert any(f"{slot}: {bad_id} not allowed" in v for v in violations(lambda d: d[slot].update(id=bad_id)))


def test_chrome_of_the_wrong_family_is_rejected():
    assert any("not a nav" in v for v in violations(lambda d: d["nav"].update(id="HERO-01")))


def test_nav_or_footer_inside_a_page_is_rejected():
    assert any("belong in the top-level" in v for v in violations(lambda d: sections(d)[2].update(id="FOOTER-01")))


def test_duplicate_and_reserved_keys_are_rejected():
    assert any("duplicate section key" in v for v in violations(lambda d: sections(d)[2].update(key=sections(d)[1]["key"])))
    assert any("reserved" in v for v in violations(lambda d: sections(d)[1].update(key="nav")))


def test_home_page_is_required():
    assert any("home page" in v for v in violations(lambda d: d["pages"][0].update(slug="/about")))


def test_too_few_body_sections_is_rejected():
    assert any("body sections" in v for v in violations(lambda d: d["pages"][0].update(sections=sections(d)[:3])))


def _with_inner_page(d, section_ids):
    d["pages"].append({
        "slug": "/work", "title": "Work",
        "sections": [{"key": f"w{i}", "id": sid, "surface": "base", "intent": "x"} for i, sid in enumerate(section_ids)],
    })


def _ids_for(family_prefixes):
    return [next(i for i, e in LIB.catalog.items() if i.startswith(p) and "G_EDITORIAL_LIGHT" in e["archetypes"]) for p in family_prefixes]


def test_inner_page_may_start_without_a_hero_and_be_a_single_section():
    assert violations(lambda d: _with_inner_page(d, _ids_for(["CONTACT"]))) == []
    assert violations(lambda d: _with_inner_page(d, _ids_for(["WORK", "CTA"]))) == []


def test_inner_page_over_the_maximum_is_still_rejected():
    ids = _ids_for(["WORK", "CTA", "FAQ", "PROCESS", "STATS", "TEAM", "ABOUT"])
    assert any("body sections" in v for v in violations(lambda d: _with_inner_page(d, ids)))


def test_empty_inner_page_is_rejected_by_the_schema():
    with pytest.raises(Exception, match="at least 1"):
        violations(lambda d: _with_inner_page(d, []))


def test_single_page_brief_rejects_a_multi_page_plan():
    data = copy.deepcopy(BASE)
    data["pages"].append({"slug": "/about", "title": "About", "sections": [{"key": "about_extra", "id": "ABOUT-01", "surface": "base", "intent": "x"}]})
    plan = Plan.model_validate(data)
    assert any("one-page" in v for v in validate_plan(plan, LIB, single_page=True))
    assert not any("one-page" in v for v in validate_plan(plan, LIB))  # off by default: multi-page plans stay legal


def test_single_page_brief_accepts_a_one_page_plan():
    assert validate_plan(Plan.model_validate(BASE), LIB, single_page=True) == []
