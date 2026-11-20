import pytest

from app.pipeline.color import contrast
from app.pipeline.library import load_library
from app.pipeline.schemas import Brief, Plan
from app.pipeline.tokens import cap_motion, resolve_tokens, seed_for
from tests.fakes import fake_brief, fake_plan

LIB = load_library()


def resolve(industry="agency_branding", arch="A_NEON_NOIR", **brief_kw):
    b = Brief.model_validate(fake_brief(industry=industry, **brief_kw))
    return b, resolve_tokens(b, Plan.model_validate(fake_plan(b, LIB, arch)), LIB)


def test_same_inputs_give_same_tokens_and_seed_picks_font_pair():
    _, a = resolve()
    _, b = resolve()
    assert a.tokens == b.tokens and a.theme.font_pair == (0 if a.seed < 50 else 1)


def test_different_business_names_change_the_seed():
    names = ("Aa", "Bb", "Cc", "Dd", "Ee", "Ff")
    seeds = {seed_for(Brief.model_validate(fake_brief(business_name=n))) for n in names}
    assert len(seeds) > 3


@pytest.mark.parametrize("industry", ["healthcare_clinic", "legal_consulting", "fintech_finance"])
def test_cautious_industries_cap_motion_and_raise_body_size(industry):
    _, r = resolve(industry, "H_SWISS_PREMIUM")
    assert r.theme.motion_level <= 1 and r.tokens["body-size"] == "17px"


def test_trust_four_caps_motion_at_two_trust_five_at_one():
    def personality(trust):
        return {"energy": 3, "luxury": 3, "playfulness": 3, "tech": 3, "trust": trust}

    b4 = Brief.model_validate(fake_brief(personality=personality(4)))
    b5 = Brief.model_validate(fake_brief(personality=personality(5)))
    assert cap_motion(3, b4) == 2 and cap_motion(3, b5) == 1


def test_brand_colour_becomes_accent_with_readable_foreground():
    _, r = resolve(brand_colors=["#FF3366"])
    assert r.tokens["accent"] == "#FF3366"
    assert contrast(r.tokens["accent-fg"], r.tokens["accent"]) >= 4.5


def test_very_dark_brand_colour_on_dark_theme_goes_to_accent_2():
    _, r = resolve(brand_colors=["#101040"])
    assert r.tokens["accent-2"] == "#101040" and r.tokens["accent"] != "#101040"


def test_second_brand_colour_is_accent_2_and_third_is_ignored():
    _, r = resolve(brand_colors=["#FF3366", "#3366FF", "#33FF66"])
    assert r.tokens["accent-2"] == "#3366FF" and any("ignored" in n for n in r.notes)


def test_light_preference_merges_variant_and_recomputes_accent_fg():
    _, r = resolve(arch="A_NEON_NOIR", mode_preference="light")
    assert r.theme.mode == "light" and r.tokens["bg"] == "#F5F5F0"
    assert contrast(r.tokens["accent-fg"], r.tokens["accent"]) >= 4.5


def test_light_preference_on_archetype_without_variant_keeps_native_mode():
    _, r = resolve(arch="F_SPATIAL_GLOW", mode_preference="light")
    assert r.theme.mode == "dark" and any("no variant" in n for n in r.notes)


@pytest.mark.parametrize("arch", list(LIB.archetypes))
def test_every_archetype_meets_contrast_floors(arch):
    _, r = resolve(arch=arch)
    t = r.tokens
    assert contrast(t["fg"], t["bg"]) >= 7 and contrast(t["accent"], t["bg"]) >= 3
    assert contrast(t["accent-fg"], t["accent"]) >= 4.5
