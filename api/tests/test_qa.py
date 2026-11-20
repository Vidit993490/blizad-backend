"""Phase 3 gate: injected defects are caught by qa.py, and the review loop fixes or escalates them."""
import copy

import pytest

from app.pipeline.library import load_library
from app.pipeline.patching import PatchRejected, apply_patch
from app.pipeline.qa import check_content, check_plan, check_tokens, pointer, run_automated_checks, walk
from app.pipeline.reviewer import MAX_PASSES, Review, effective_verdict, run_review
from app.pipeline.schemas import Brief, Plan
from app.pipeline.tokens import resolve_tokens
from tests.fakes import ScriptedLLM, fake_brief, fake_content, fake_plan

LIB = load_library()


def build(industry="agency_branding", arch="G_EDITORIAL_LIGHT", **brief_kw):
    brief = Brief.model_validate(fake_brief(industry=industry, **brief_kw))
    plan = Plan.model_validate(fake_plan(brief, LIB, arch))
    tokens = resolve_tokens(brief, plan, LIB).tokens
    return brief, plan, fake_content(plan, LIB), tokens


def clean_build(industry="agency_branding", arch="G_EDITORIAL_LIGHT"):
    """A site that passes every automated check: real clients in the brief, safe hrefs, invented proof flagged."""
    brief, plan, content, tokens = build(industry, arch, provided_content={"clients": ["Acme"]})
    for path, value in list(walk(content)):
        if path[-1] == "href":
            _set(content, path, "#contact")
    for key, entry_id in plan.section_ids().items():
        for field in ("items", "plans"):
            if entry_id.startswith(("STATS", "TESTI", "PRICING")):
                for item in content[key].get(field, []):
                    item["sample"] = True
    assert run_automated_checks(brief, plan, content, tokens, LIB) == []
    return brief, plan, content, tokens


def _set(doc, path, value):
    for k in path[:-1]:
        doc = doc[k]
    doc[path[-1]] = value


def problems(issues):
    return " | ".join(i.problem for i in issues)


# ---------------------------------------------------------------- automated checks

def test_clean_site_has_zero_issues():
    brief, plan, content, tokens = clean_build()
    assert run_automated_checks(brief, plan, content, tokens, LIB) == []


@pytest.mark.parametrize("arch", list(LIB.archetypes))
def test_resolved_tokens_pass_contrast_for_every_archetype(arch):
    _, _, _, tokens = build(arch=arch)
    assert check_tokens(tokens) == []


def test_raw_preset_with_bad_contrast_is_flagged_with_a_pointer():
    raw = dict(LIB.archetypes["G_EDITORIAL_LIGHT"]["tokens"])
    assert {i.path for i in check_tokens(raw)} == {"/tokens/accent-fg", "/tokens/accent"}
    broken = {**raw, "fg": raw["bg"]}
    assert any(i.path == "/tokens/fg" and i.severity == "high" for i in check_tokens(broken))


def test_banned_words_match_whole_words_only():
    brief, plan, content, _ = build()
    content["hero"]["lead"] = "We leverage a robust stack and robustness is fine"
    found = [i.problem for i in check_content(content, plan, LIB, brief) if i.path == "/content/hero/lead"]
    assert 'banned phrase "leverage"' in found and 'banned phrase "robust"' in found and len(found) == 2


def test_banned_multiword_phrase_is_caught_case_insensitively():
    brief, plan, content, _ = build()
    content["hero"]["lead"] = "Look No Further for your next site"
    assert any("look no further" in i.problem for i in check_content(content, plan, LIB, brief))


def test_hero_headline_over_nine_words_is_flagged_but_nine_is_fine():
    brief, plan, content, _ = build()
    content["hero"]["headline"] = " ".join(["word"] * 10)
    assert any(i.path == "/content/hero/headline" for i in check_content(content, plan, LIB, brief))
    content["hero"]["headline"] = " ".join(["word"] * 9)
    assert not any(i.path == "/content/hero/headline" for i in check_content(content, plan, LIB, brief))


@pytest.mark.parametrize("bad", ["javascript:alert(1)", "data:text/html,<script>", "//evil.example/x", "  JaVaScRiPt:1", "ftp://x"])
def test_unsafe_urls_are_high_severity(bad):
    brief, plan, content, _ = build()
    content["hero"]["cta"]["href"] = bad
    hits = [i for i in check_content(content, plan, LIB, brief) if i.path == "/content/hero/cta/href"]
    assert hits and hits[0].severity == "high"


@pytest.mark.parametrize("ok", ["https://example.com", "mailto:a@b.co", "tel:+911234", "#contact", "/work"])
def test_safe_urls_pass(ok):
    brief, plan, content, _ = build()
    content["hero"]["cta"]["href"] = ok
    assert not any(i.path == "/content/hero/cta/href" for i in check_content(content, plan, LIB, brief))


def test_invented_media_url_is_flagged_when_user_gave_no_assets():
    brief, plan, content, _ = build()
    content["hero"]["image"] = {"alt": "x", "src": "https://cdn.example.com/a.jpg"}
    assert any("invented media" in i.problem for i in check_content(content, plan, LIB, brief))
    brief_with_assets = brief.model_copy(update={"assets": brief.assets.model_copy(update={"images": True})})
    assert not any("invented media" in i.problem for i in check_content(content, plan, LIB, brief_with_assets))


def test_logo_section_without_real_clients_is_flagged():
    brief, plan, _, _ = build(industry="agency_marketing", arch="A_NEON_NOIR")
    assert any(s.id.startswith("LOGOS") for p in plan.pages for s in p.sections)
    assert any("invented logos" in i.problem for i in check_plan(plan, LIB, brief))
    given = brief.model_copy(update={"provided_content": brief.provided_content.model_copy(update={"clients": ["Acme"]})})
    assert not any("invented logos" in i.problem for i in check_plan(plan, LIB, given))


def test_unflagged_invented_stats_and_testimonials_get_a_deterministic_fix():
    brief, plan, content, _ = build(industry="agency_marketing", arch="A_NEON_NOIR")
    issues = check_content(content, plan, LIB, brief)
    sample_issues = [i for i in issues if i.fix == {"sample": True}]
    assert sample_issues and all(i.severity == "high" for i in sample_issues)


def test_too_many_cta_labels_is_flagged():
    brief, plan, content, _ = build()
    labelled = [k for k, v in content.items() if isinstance(v, dict) and isinstance(v.get("cta"), dict)]
    assert len(labelled) >= 3
    for n, key in enumerate(labelled):
        content[key]["cta"]["label"] = f"Label number {n}"
    content["footer"]["cta"] = {"label": "Another label", "href": "#x"}
    assert any("CTA labels" in i.problem for i in check_content(content, plan, LIB, brief))
    for key in labelled:
        content[key]["cta"]["label"] = "Book a call"
    content["footer"]["cta"]["label"] = "Book a call"
    assert not any("CTA labels" in i.problem for i in check_content(content, plan, LIB, brief))


def test_pointer_escapes_slashes_and_tildes():
    assert pointer("a/b", "c~d", 3) == "/a~1b/c~0d/3"


# ---------------------------------------------------------------- patching

DOC = {"plan": {"theme": {"accent": "#000"}, "archetype": "X", "pages": [{"sections": [{"surface": "base"}]}]}, "content": {"hero": {"headline": "h"}}, "tokens": {"accent": "#fff"}}


def test_patch_sets_nested_values_and_does_not_mutate_the_original():
    out = apply_patch(DOC, "/content/hero/headline", "new")
    assert out["content"]["hero"]["headline"] == "new" and DOC["content"]["hero"]["headline"] == "h"
    assert apply_patch(DOC, "/plan/pages/0/sections/0/surface", "inverse")["plan"]["pages"][0]["sections"][0]["surface"] == "inverse"


def test_dict_patch_onto_dict_merges():
    out = apply_patch(DOC, "/content/hero", {"sample": True})
    assert out["content"]["hero"] == {"headline": "h", "sample": True}


@pytest.mark.parametrize("pointer_", ["/tokens/accent", "/tokens", "/plan/theme/accent", "/plan/archetype"])
def test_code_owned_paths_cannot_be_patched(pointer_):
    with pytest.raises(PatchRejected):
        apply_patch(DOC, pointer_, "#123456")


@pytest.mark.parametrize("pointer_", ["no-slash", "/content/ghost/headline", "/plan/pages/9/sections", "/plan/pages/x/sections"])
def test_bad_pointers_are_rejected(pointer_):
    with pytest.raises(PatchRejected):
        apply_patch(DOC, pointer_, 1)


# ---------------------------------------------------------------- verdict logic

@pytest.mark.parametrize("score, severities, expected", [
    (90, [], "ship"), (85, [], "ship"), (84, [], "patch"), (95, ["high"], "patch"),
    (70, [], "patch"), (69, [], "regenerate"), (30, ["high"], "regenerate"),
])
def test_effective_verdict_follows_the_pack_rules_not_the_models_label(score, severities, expected):
    review = Review(score=score, verdict="ship", issues=[{"severity": s, "path": "/x", "problem": "p"} for s in severities])
    assert effective_verdict(review) == expected


# ---------------------------------------------------------------- the review loop

def review(score=92, issues=(), verdict="ship"):
    return {"score": score, "issues": list(issues), "verdict": verdict}


def test_code_adds_missing_sample_flags_without_the_model_and_the_site_ships():
    brief, plan, content, tokens = clean_build()
    stats = next(k for k, i in plan.section_ids().items() if i.startswith("STATS"))
    for item in content[stats]["items"]:
        del item["sample"]
    llm = ScriptedLLM(review=[review()])
    out = run_review(llm, LIB, brief, plan, content, tokens)
    assert out.status == "patched" and out.passes == 1 and out.score == 92 and len(llm.calls) == 1
    assert all(it["sample"] for it in out.content[stats]["items"]) and out.remaining == []


def test_untouched_clean_site_reports_shipped():
    brief, plan, content, tokens = clean_build()
    out = run_review(ScriptedLLM(review=[review()]), LIB, brief, plan, content, tokens)
    assert out.status == "shipped" and out.dropped_patches == []


def test_reviewer_patch_fixes_a_banned_word_and_the_lint_result_is_shown_to_the_model():
    brief, plan, content, tokens = clean_build()
    content["hero"]["lead"] = "We leverage design to grow you"
    fix = {"severity": "medium", "path": "/content/hero/lead", "problem": "banned word", "fix": "We use design to grow you"}
    llm = ScriptedLLM(review=[review(78, [fix], "patch"), review(90)])
    out = run_review(llm, LIB, brief, plan, content, tokens)
    assert out.content["hero"]["lead"] == "We use design to grow you"
    assert "leverage" in llm.calls[0]["system"] and out.status == "patched" and out.passes == 2
    assert not any("banned" in i.problem for i in out.remaining)


def test_two_inverse_sections_are_fixed_by_a_plan_patch():
    brief, plan, content, tokens = clean_build()
    data = plan.model_dump(mode="json")
    sections = data["pages"][0]["sections"]
    assert sum(s["surface"] == "inverse" for s in sections) == 1  # the recipe's own inverse moment
    extra = next(i for i, s in enumerate(sections) if s["surface"] == "base" and i > 0)
    sections[extra]["surface"] = "inverse"
    bad_plan = Plan.model_validate(data)
    assert any("inverse sections" in i.problem for i in run_automated_checks(brief, bad_plan, content, tokens, LIB))
    fix = {"severity": "high", "path": f"/plan/pages/0/sections/{extra}/surface", "problem": "two inverse", "fix": "base"}
    llm = ScriptedLLM(review=[review(80, [fix], "patch"), review(90)])
    out = run_review(llm, LIB, brief, bad_plan, content, tokens)
    assert sum(s.surface == "inverse" for s in out.plan.pages[0].sections) == 1
    assert out.status == "patched" and out.remaining == [] and out.passes == 2


def test_patches_that_break_the_schema_or_touch_code_owned_paths_are_dropped_not_applied():
    brief, plan, content, tokens = clean_build()
    fixes = [
        {"severity": "medium", "path": "/content/hero/cta", "problem": "x", "fix": "not an object"},
        {"severity": "medium", "path": "/tokens/accent", "problem": "x", "fix": "#ff00ff"},
        {"severity": "medium", "path": "/content/nope/x", "problem": "x", "fix": "y"},
    ]
    llm = ScriptedLLM(review=[review(80, fixes, "patch"), review(90)])
    out = run_review(llm, LIB, brief, plan, copy.deepcopy(content), tokens)
    assert len(out.dropped_patches) == 3 and out.content["hero"]["cta"] == content["hero"]["cta"]
    assert tokens["accent"] != "#ff00ff"


def test_loop_stops_after_two_passes_and_reports_what_is_left():
    brief, plan, content, tokens = clean_build()
    content["hero"]["cta"]["href"] = "javascript:alert(1)"
    llm = ScriptedLLM(review=[review(80, [], "patch")] * 5)
    out = run_review(llm, LIB, brief, plan, content, tokens)
    assert MAX_PASSES == 2  # the pack's limit; changing it is a product decision
    assert len(llm.calls) == 2 and out.passes == 2
    assert out.status == "regenerate" and out.failing_step == "copy"
    assert any("unsafe" in i.problem for i in out.remaining)


def test_low_score_asks_to_regenerate_the_failing_step_without_patching():
    brief, plan, content, tokens = clean_build()
    llm = ScriptedLLM(review=[review(55, [{"severity": "high", "path": "/plan/pages/0/sections/1/id", "problem": "wrong archetype fit"}], "regenerate")])
    out = run_review(llm, LIB, brief, plan, content, tokens)
    assert out.status == "regenerate" and out.failing_step == "plan" and len(llm.calls) == 1


def test_a_lying_ship_verdict_cannot_pass_a_site_with_a_high_lint_issue():
    brief, plan, content, tokens = clean_build()
    content["hero"]["cta"]["href"] = "javascript:alert(1)"
    llm = ScriptedLLM(review=[review(99, [], "ship"), review(99, [], "ship")])
    out = run_review(llm, LIB, brief, plan, content, tokens)
    assert out.status == "regenerate"


def test_review_output_with_bad_shape_is_retried_then_fails_with_a_coded_error():
    from app.pipeline.llm import StageError

    brief, plan, content, tokens = build()
    with pytest.raises(StageError):
        run_review(ScriptedLLM(review=[{"score": 500}, {"nope": 1}]), LIB, brief, plan, content, tokens)


# ---------------------------------------------------------------- list patches
LIST_DOC = {"content": {"svc": {"items": [{"title": "a", "text": "1"}, {"title": "b", "text": "2"}, {"title": "c", "text": "3"}, {"title": "d", "text": "4"}]}}}


def test_shorter_list_patch_overlays_by_position_and_keeps_the_tail():
    out = apply_patch(LIST_DOC, "/content/svc/items", [{"title": "A!"}, {"title": "B!"}])
    assert [i["title"] for i in out["content"]["svc"]["items"]] == ["A!", "B!", "c", "d"]
    assert out["content"]["svc"]["items"][0]["text"] == "1"
    assert len(LIST_DOC["content"]["svc"]["items"]) == 4


def test_equal_or_longer_list_patch_replaces_the_list():
    new = [{"title": str(n), "text": "x"} for n in range(5)]
    assert apply_patch(LIST_DOC, "/content/svc/items", new)["content"]["svc"]["items"] == new


def test_a_bare_object_cannot_replace_a_list():
    with pytest.raises(PatchRejected, match="whole list"):
        apply_patch(LIST_DOC, "/content/svc/items", {"title": "x"})
