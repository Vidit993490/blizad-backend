"""'Try another look': a new Style DNA for an existing version, with the SAME content and zero LLM calls.

Every restyle moves to a DIFFERENT aesthetic family that still fits the brief (the code score's top 6, within half of
the best), so each click is visibly new. Hero, nav and footer take the first of the new style's options that the
existing content validates against (content written for one layout often fits several); body sections are swapped
only for layouts that share their schema. Nothing is written unless the whole result validates.
"""
from __future__ import annotations

import random
from collections.abc import Mapping, Sequence
from typing import Any

from app.pipeline.director_v2 import validate_plan_v2
from app.pipeline.library import Library
from app.pipeline.schemas import Brief, Plan, Theme, validate_content
from app.pipeline.style_dna import DNA, V2Library, assign_layouts, resolve_tokens_v2, sample_dna, score_styles

STYLE_POOL, STYLE_FLOOR = 6, 0.5


class NotRestylable(Exception):
    """The version has no Style DNA (a v1 site): there is no schema-safe set of alternatives to draw from."""


class RestyleInvalid(Exception):
    """The new look would not validate against the existing content. Never written; the caller answers with an error."""

    def __init__(self, problems: Sequence[str]):
        super().__init__("; ".join(problems[:5]))
        self.problems = list(problems)


def restyle_version(
    version: Mapping[str, Any], v2: V2Library, lib: Library, *, salt: str, recent: Sequence[Mapping[str, Any]] = (),
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Returns (plan, tokens) as stored in wb_versions. `lib` is the merged library (load_library_v2())."""
    plan = Plan.model_validate(version["plan"])
    if not plan.style:
        raise NotRestylable
    brief = Brief.model_validate(version["brief"])
    content: Mapping[str, Any] = version["content"]
    old = DNA.from_json(plan.style)
    memory = [*recent, old.to_json()]
    rng = random.Random(f"restyle|{salt}")

    new = sample_dna(brief, v2, salt=salt, recent=memory, force_style=_next_style(brief, v2, old, memory, rng))
    style = v2.styles[new.style]

    def fits(entry_id: str, key: str) -> bool:
        return entry_id in lib.catalog and key in content and not lib.schema(entry_id).validate(content[key])[1]

    def pick(key: str, first: str, pool: Sequence[str], fallback: str) -> str:
        rest = [i for i in pool if i != first and new.style in v2.restricted.get(i, [new.style])]
        rng.shuffle(rest)
        return next((i for i in [first, *rest] if fits(i, key)), fallback)

    new.hero = pick("hero", new.hero, [*style["hero"], *v2.layouts_for(v2.schema_of(old.hero))], old.hero)
    new.nav = pick("nav", new.nav, style["nav"], old.nav)
    new.footer = pick("footer", new.footer, style["footer"], old.footer)
    body = [s for page in plan.pages for s in page.sections if not s.id.startswith("HERO-")]
    assign_layouts(new, v2, [{"key": s.key, "schema": v2.schema_of(s.id)} for s in body], recent=memory)
    tokens, notes = resolve_tokens_v2(new, v2, brief)

    out = plan.model_copy(deep=True)
    out.archetype = v2.styles[new.style]["legacy_archetype"]
    out.theme = Theme(accent=tokens["accent"], accent_2=tokens.get("accent-2"), font_pair=0, motion_level=new.motion, mode=new.mode)  # type: ignore[arg-type]
    out.nav.id, out.footer.id = new.nav, new.footer
    for page in out.pages:
        for s in page.sections:
            s.id = new.hero if s.id.startswith("HERO-") else new.layouts.get(s.key, s.id)
    out.style = new.to_json()

    problems = validate_plan_v2(out, v2)
    _, content_problems = validate_content(out, version["content"], lib)
    if problems or content_problems:
        raise RestyleInvalid([*problems, *content_problems])
    return out.model_dump(mode="json"), {"tokens": tokens, "theme": out.theme.model_dump(mode="json"), "seed": 0, "notes": notes}


def _next_style(brief: Brief, v2: V2Library, old: DNA, memory: Sequence[Mapping[str, Any]], rng: random.Random) -> str:
    """A different family that still fits: weighted by fit, steered away from families used recently."""
    scores = score_styles(brief, v2)
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    best = ranked[0][1]
    pool = [sid for sid, sc in ranked[:STYLE_POOL] if sc >= STYLE_FLOOR * best and sid != old.style] or \
           [sid for sid, _ in ranked if sid != old.style][:1]
    used = [m.get("style") for m in memory]
    weights = [scores[sid] ** 2 / (1 + used.count(sid)) for sid in pool]
    return rng.choices(pool, weights=weights, k=1)[0]
