"""generate_site with the reviewer wired in: a rejected site redoes only its failing step, once, and is
never returned if it still fails."""
import copy

import pytest

from app.pipeline.context import MAX_FEEDBACK_LINE_CHARS, MAX_FEEDBACK_LINES, with_feedback
from app.pipeline.library import load_library
from app.pipeline.llm import StageError
from app.pipeline.orchestrator import MAX_REGENERATIONS, generate_site
from app.pipeline.schemas import Brief, Plan
from tests.fakes import ScriptedLLM, fake_brief, fake_content, fake_plan, flag_samples

LIB = load_library()
SHIP = {"score": 90, "issues": [], "verdict": "ship"}


def site_parts(clients=("Acme",), drop_logos=False):
    """(brief, plan dict, content) for a site that passes every automated check."""
    brief = Brief.model_validate(fake_brief(industry="agency_branding", provided_content={"clients": list(clients)}))
    plan_dict = fake_plan(brief, LIB, "G_EDITORIAL_LIGHT")
    if drop_logos:
        sections = plan_dict["pages"][0]["sections"]
        plan_dict["pages"][0]["sections"] = [s for s in sections if not s["id"].startswith("LOGOS")]
    plan = Plan.model_validate(plan_dict)
    return brief, plan_dict, flag_samples(fake_content(plan, LIB), plan)


def calls(llm, stage):
    return [c for c in llm.calls if c["stage"] == stage]


def test_regeneration_budget_is_one():
    assert MAX_REGENERATIONS == 1  # a product decision: each retry costs a full model round-trip


def test_good_site_ships_with_zero_regenerations():
    brief, plan_dict, content = site_parts()
    llm = ScriptedLLM(intake=[brief.model_dump(mode="json")], plan=[plan_dict], copy=[content], review=[SHIP])
    stages = []
    site = generate_site(llm, "request", lib=LIB, on_stage=stages.append)
    assert stages == ["intake", "plan", "copy", "review"]
    assert site.regenerations == 0 and site.review_status == "shipped" and site.score == 90
    assert [c["temperature"] for c in llm.calls] == [0.2, 0.4, 0.8, 0.1]


def test_bad_copy_regenerates_only_the_copy_with_the_reviewers_complaints():
    brief, plan_dict, good = site_parts()
    bad = copy.deepcopy(good)
    bad["hero"]["cta"]["href"] = "javascript:alert(1)"
    llm = ScriptedLLM(intake=[brief.model_dump(mode="json")], plan=[plan_dict], copy=[bad, good], review=[SHIP])
    stages = []
    site = generate_site(llm, "request", lib=LIB, on_stage=stages.append)
    assert stages == ["intake", "plan", "copy", "review", "copy", "review"]
    assert len(calls(llm, "plan")) == 1 and len(calls(llm, "copy")) == 2
    first, second = (c["user"] for c in calls(llm, "copy"))
    assert "quality review" not in first
    assert "quality review" in second and "unsafe or unsupported url" in second and "review score 90/100" in second
    assert site.regenerations == 1 and site.review_status == "shipped"
    assert site.content["hero"]["cta"]["href"] == "#contact"


def test_invented_logos_regenerate_the_plan_and_then_the_copy():
    brief, plan_with_logos, content_1 = site_parts(clients=())
    _, plan_without_logos, content_2 = site_parts(clients=(), drop_logos=True)
    assert any(s["id"].startswith("LOGOS") for s in plan_with_logos["pages"][0]["sections"])
    llm = ScriptedLLM(
        intake=[brief.model_dump(mode="json")],
        plan=[plan_with_logos, plan_without_logos],
        copy=[content_1, content_2],
        review=[SHIP],
    )
    stages = []
    site = generate_site(llm, "request", lib=LIB, on_stage=stages.append)
    assert stages == ["intake", "plan", "copy", "review", "plan", "copy", "review"]
    first_plan_user, second_plan_user = (c["user"] for c in calls(llm, "plan"))
    assert "invented logos" not in first_plan_user and "invented logos" in second_plan_user
    assert not any(s.id.startswith("LOGOS") for s in site.plan.pages[0].sections)
    assert site.regenerations == 1 and set(site.content) == set(site.plan.section_ids())


def test_a_site_that_keeps_failing_is_never_returned():
    brief, plan_dict, content = site_parts()
    reject = {
        "score": 50, "verdict": "regenerate",
        "issues": [{"severity": "high", "path": "/content/hero/lead", "problem": "generic copy"}],
    }
    llm = ScriptedLLM(intake=[brief.model_dump(mode="json")], plan=[plan_dict], copy=[content], review=[reject])
    with pytest.raises(StageError) as err:
        generate_site(llm, "request", lib=LIB)
    assert err.value.code == "quality_failed" and err.value.stage == "review"
    assert err.value.problems[0] == "review score 50/100" and "/content/hero/lead: generic copy" in err.value.problems
    assert len(calls(llm, "copy")) == 1 + MAX_REGENERATIONS and len(calls(llm, "review")) == 1 + MAX_REGENERATIONS
    assert len(calls(llm, "plan")) == 1  # the copy was the failing step, so the plan is not redone


def test_unresolved_high_lint_after_the_pass_cap_also_ends_in_quality_failed():
    brief, plan_dict, good = site_parts()
    bad = copy.deepcopy(good)
    bad["hero"]["cta"]["href"] = "javascript:alert(1)"
    llm = ScriptedLLM(intake=[brief.model_dump(mode="json")], plan=[plan_dict], copy=[bad, bad], review=[SHIP])
    with pytest.raises(StageError) as err:
        generate_site(llm, "request", lib=LIB)
    assert err.value.code == "quality_failed" and any("unsafe" in p for p in err.value.problems)


def test_feedback_is_bounded_and_absent_feedback_changes_nothing():
    assert with_feedback("Write.", []) == "Write."
    many = [f"line {i} " + "x" * 500 for i in range(50)]
    listed = with_feedback("Write.", many).splitlines()[3:]
    assert len(listed) == MAX_FEEDBACK_LINES and all(len(line) <= MAX_FEEDBACK_LINE_CHARS + 2 for line in listed)


def test_reviewer_patches_addressed_by_bare_section_key_are_applied():
    """A real model writes '/hero/lead', not '/content/hero/lead' (the pack's P5 prompt names no root)."""
    brief, plan_dict, content = site_parts()
    review = {"score": 80, "verdict": "patch", "issues": [
        {"severity": "medium", "path": "/hero/lead", "problem": "vague", "fix": "We build brands that sell."}]}
    llm = ScriptedLLM(intake=[brief.model_dump(mode="json")], plan=[plan_dict], copy=[content],
                      review=[review, SHIP])
    site = generate_site(llm, "request", lib=LIB)
    assert site.content["hero"]["lead"] == "We build brands that sell."
    assert site.dropped_patches == () and site.review_status == "patched"


def test_rooting_never_reaches_protected_paths():
    from app.pipeline.reviewer import _rooted

    content = {"hero": {}}
    assert _rooted("/hero/lead", content) == "/content/hero/lead"
    assert _rooted("/content/hero/lead", content) == "/content/hero/lead"
    for protected in ("/tokens/accent", "/plan/theme/accent", "/plan/archetype"):
        assert _rooted(protected, content) == protected
    assert _rooted("/ghost/x", content) == "/ghost/x"
