import json
from pathlib import Path

import pytest

from app.pipeline.props import PropsSyntaxError, SectionSchema, parse_props

CATALOG = json.loads((Path(__file__).resolve().parent.parent / "app/library/catalog.json").read_text(encoding="utf-8"))


def schema(entry_id: str) -> SectionSchema:
    return SectionSchema(entry_id, CATALOG)


def img(alt="A photo"):
    return {"alt": alt, "image_prompt": "moody photograph of a studio"}


def cta(label="Book a call"):
    return {"label": label, "href": "#contact"}


def test_every_catalog_entry_parses():
    for entry_id in CATALOG:
        schema(entry_id)


def test_reference_resolves_to_target_fields():
    assert schema("WORK-04").tree == schema("HERO-06").tree


def test_unresolvable_references_are_rejected():
    with pytest.raises(PropsSyntaxError):
        parse_props("same as NOPE-99", CATALOG)
    loop = {"X-01": {"props": "same as Y-01"}, "Y-01": {"props": "same as X-01"}}
    with pytest.raises(PropsSyntaxError):
        parse_props("same as X-01", loop)


@pytest.mark.parametrize("bad", ["{ a, }b", "{ a: Wat }", "{ a: string[3-x] }", "{ a(unclosed }"])
def test_malformed_notation_raises(bad):
    with pytest.raises((PropsSyntaxError, ValueError)):
        parse_props(bad, CATALOG)


def test_valid_hero_passes_and_optionals_may_be_absent():
    model, problems = schema("HERO-01").validate(
        {"eyebrow": "Studio", "headline": "We build *calm* sites", "lead": "Short lead.", "primary": cta()}
    )
    assert problems == [] and model is not None


def test_missing_required_field_is_reported_with_its_path():
    model, problems = schema("HERO-01").validate({"eyebrow": "x", "headline": "h", "primary": cta()})
    assert model is None and any("lead" in p for p in problems)


def test_unknown_field_is_rejected_so_typos_cannot_slip_through():
    _, problems = schema("CTA-03").validate({"marquee_text": "Let's talk", "cta": cta(), "headine": "oops"})
    assert problems


def test_array_minimum_and_maximum_bounds():
    base = {"eyebrow": "FAQ", "headline": "Questions"}
    item = {"q": "Q?", "a": "A."}
    _, too_few = schema("FAQ-01").validate({**base, "items": [item] * 4})  # [5-8]
    _, too_many = schema("FAQ-01").validate({**base, "items": [item] * 9})
    ok, none = schema("FAQ-01").validate({**base, "items": [item] * 5})
    assert too_few and too_many and ok is not None and none == []


def test_exact_length_rule_with_alternatives():
    logos = lambda n: [{"name": f"c{i}"} for i in range(n)]
    base = {"headline": "Trusted"}
    assert schema("LOGOS-02").validate({**base, "logos": logos(8)})[1] == []
    assert schema("LOGOS-02").validate({**base, "logos": logos(12)})[1] == []
    _, problems = schema("LOGOS-02").validate({**base, "logos": logos(10)})
    assert any("not in [8, 12]" in p for p in problems)


def test_exact_length_inside_nested_array_items():
    pillar = {"title": "t", "text": "x"}
    content = {"headline": "h", "lead": "l", "primary": cta(), "pillars": [pillar] * 2}  # HERO-04 needs exactly 3
    _, problems = schema("HERO-04").validate(content)
    assert any("pillars" in p for p in problems)
    content["pillars"] = [pillar] * 3
    assert schema("HERO-04").validate(content)[1] == []


def test_numbers_and_wrong_types():
    items = [{"value": 120, "label": "projects"}] * 3
    assert schema("STATS-01").validate({"items": items})[1] == []
    _, problems = schema("STATS-01").validate({"items": [{"value": "lots", "label": "projects"}] * 3})
    assert problems


def test_image_slot_requires_alt_and_sample_flag_is_allowed():
    ok = {"eyebrow": "e", "headline": "h", "lead": "l", "primary": cta(), "image": {**img(), "sample": True}}
    assert schema("HERO-05").validate(ok)[1] == []
    bad = {**ok, "image": {"image_prompt": "no alt"}}
    assert schema("HERO-05").validate(bad)[1]


def test_sample_flag_accepted_on_items():
    items = [{"quote": "Great.", "name": "A", "role": "CEO", "sample": True}] * 6
    assert schema("TESTI-02").validate({"eyebrow": "e", "headline": "h", "items": items})[1] == []


def test_non_dict_input_does_not_crash():
    for junk in (None, [], "text", 5):
        model, problems = schema("CTA-02").validate(junk)
        assert model is None and problems


def test_untyped_boolean_and_number_fields_are_not_strings():
    plan = {"name": "Pro", "price_monthly": 49, "period": "mo", "description": "d",
            "features": ["a", "b", "c", "d"], "cta": cta(), "featured": True}
    pricing = {"eyebrow": "e", "headline": "h", "currency": "USD", "plans": [plan, {**plan, "featured": False}]}
    assert schema("PRICING-01").validate(pricing)[1] == []
    stats = [{"value": 4.9, "decimals": 1, "label": "rating", "sample": True}] * 3
    assert schema("STATS-01").validate({"items": stats})[1] == []
    _, problems = schema("STATS-01").validate({"items": [{"value": 1, "label": "x", "decimals": "one"}] * 3})
    assert problems
