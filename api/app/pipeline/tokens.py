"""resolve_tokens: the ONLY place that decides accent, mode, font pair, motion level and body size.

The pack lets the Design Director pick these. We do not: they are rules, so code applies them
(variation seed, brand-colour handling from 02-intake section 5, motion caps, variant merging,
accent-fg and contrast). The director's `theme` is overwritten by the result, and the
renderer writes `tokens` out verbatim, so there is exactly one implementation of these rules.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, cast

from app.pipeline.color import contrast, ensure_contrast, lightness, readable_on
from app.pipeline.library import Library
from app.pipeline.schemas import Brief, Plan, Theme
from app.pipeline.seed import variation_seed

# Industries where the pack caps motion at 1 and requires body text >= 17px (02-intake, override 4).
CAUTIOUS_INDUSTRIES = frozenset({"healthcare_clinic", "legal_consulting", "fintech_finance"})
MIN_ACCENT_CONTRAST = 3.0
VERY_DARK, VERY_LIGHT = 0.25, 0.85


@dataclass(frozen=True)
class ResolvedTokens:
    tokens: dict[str, str]
    theme: Theme
    seed: int
    notes: list[str] = field(default_factory=list)


def seed_for(brief: Brief) -> int:
    return variation_seed(brief.business_name + brief.industry)


def cap_motion(default: int, brief: Brief) -> int:
    if brief.industry in CAUTIOUS_INDUSTRIES or brief.personality.trust == 5:
        return min(default, 1)
    if brief.personality.trust == 4:
        return min(default, 2)
    return default


def _pick_mode(
    brief: Brief, archetype: dict[str, Any], requested: str, notes: list[str]
) -> Literal["dark", "light"]:
    native: Literal["dark", "light"] = archetype["mode"]
    wanted = requested if brief.mode_preference == "any" else brief.mode_preference
    if wanted == native:
        return native
    variant = "lightVariant" if wanted == "light" else "darkVariant"
    if variant in archetype:
        return cast(Literal["dark", "light"], wanted)
    notes.append(f"{wanted} mode has no variant for this archetype; kept native {native}")
    return native


def _apply_brand_colours(
    brief: Brief, archetype: dict[str, Any], tokens: dict[str, str], seed: int, variant_sets_accent: bool, notes: list[str]
) -> None:
    """Brand-colour table from 02-intake section 5. Mutates `tokens` (accent / accent-2)."""
    options = archetype["accentOptions"]
    if not variant_sets_accent:
        tokens["accent"] = options[seed % len(options)]
    second = archetype.get("accent2Options")
    if second:
        tokens["accent-2"] = second[seed % len(second)]
    if not brief.brand_colors:
        return
    first = brief.brand_colors[0]
    on_dark = lightness(tokens["bg"]) < 0.5
    tone = lightness(first)
    if on_dark and tone < VERY_DARK:
        tokens["accent-2"] = first  # too dark to be the accent: fills only, keep the bright CTA colour
        notes.append("brand colour very dark on a dark theme: used as accent-2, archetype accent kept")
    elif not on_dark and tone > VERY_LIGHT:
        tokens["accent-2"] = first
        notes.append("brand colour very light on a light theme: used as accent-2, archetype accent kept")
    else:
        tokens["accent"] = first
        if len(brief.brand_colors) > 1:
            tokens["accent-2"] = brief.brand_colors[1]
    if len(brief.brand_colors) > 2:
        notes.append(f"ignored brand colours beyond the second: {brief.brand_colors[2:]}")


def resolve_tokens(brief: Brief, plan: Plan, lib: Library) -> ResolvedTokens:
    archetype = lib.archetypes[plan.archetype]
    seed = seed_for(brief)
    notes: list[str] = []
    mode = _pick_mode(brief, archetype, plan.theme.mode, notes)

    tokens = dict(archetype["tokens"])
    variant_sets_accent = False
    if mode != archetype["mode"]:
        variant = archetype["lightVariant" if mode == "light" else "darkVariant"]
        tokens.update(variant)
        variant_sets_accent = "accent" in variant
    _apply_brand_colours(brief, archetype, tokens, seed, variant_sets_accent, notes)

    if contrast(tokens["accent"], tokens["bg"]) < MIN_ACCENT_CONTRAST:
        fixed = ensure_contrast(tokens["accent"], tokens["bg"], MIN_ACCENT_CONTRAST)
        notes.append(f"accent {tokens['accent']} lacked contrast on bg; adjusted to {fixed}")
        tokens["accent"] = fixed
    tokens["accent-fg"] = readable_on(tokens["accent"])
    tokens["body-size"] = "17px" if brief.industry in CAUTIOUS_INDUSTRIES or brief.personality.trust >= 4 else "16px"

    theme = Theme(
        accent=tokens["accent"],
        accent_2=tokens.get("accent-2"),
        font_pair=0 if seed < 50 else 1,
        motion_level=cast(Literal[0, 1, 2, 3], cap_motion(archetype["motionDefault"], brief)),
        mode=mode,
    )
    return ResolvedTokens(tokens, theme, seed, notes)
