"""P2 v2: the LLM ranks taste + plans the story; style_dna decides the look. Drop-in for design_director.run_design_director.

    plan, tokens, dna = run_design_director_v2(llm, lib, v2, brief, salt=version_id, recent=last_40_dnas)

Returns a v1-compatible Plan (archetype = the style's legacy archetype, so P3 voice / P5 / renderer keep working)
plus `plan.style` (the DNA, stored with the version) and the resolved CSS tokens.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError

from app.pipeline import context
from app.pipeline.library import Library, Prompt
from app.pipeline.llm import LLM, call_json
from app.pipeline.schemas import Brief, FooterChoice, NavChoice, Plan, PlanPage, PlanSection, Theme
from style_dna import DNA, V2Library, assign_layouts, resolve_tokens_v2, sample_dna

TEMPERATURE = 0.7   # taste ranking + story; the look's variety comes from code, not from temperature
PROMPT_FILE = Path(__file__).resolve().parent / "prompts" / "p2v2.txt"
NON_BODY = ("NAV-", "HERO-", "FOOTER-", "WORK-04")
GROUPS = ("SERVICES-", "WORK-", "CTA-", "TESTI-", "STATS-", "CONTACT-", "LOGOS-", "ABOUT-", "PROCESS-")
MAX_ACCENT = MAX_INVERSE = 1


class PlanV2(Plan):
    """Integration: add `style: dict[str, Any] | None = None` to Plan itself and drop this subclass."""
    style: dict[str, Any] | None = None


class StyleFit(BaseModel):
    style: str
    fit: float = Field(ge=0, le=1)


class StorySection(BaseModel):
    key: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    schema_: str = Field(alias="schema")
    surface: Literal["base", "elevated", "inverse", "accent"] = "base"
    intent: str = ""


class ArtDirection(BaseModel):
    reasoning: str = ""
    style_fit: list[StyleFit] = Field(min_length=4, max_length=4)
    nav_cta_label: str = Field(min_length=2)
    sections: list[StorySection] = Field(min_length=5, max_length=9)


def body_schemas(lib: Library) -> list[str]:
    """Content kinds the LLM may place: every v1 body entry (v2 layouts share these schemas)."""
    return [k for k in lib.catalog if not k.startswith(NON_BODY)]


def style_menu(v2: V2Library) -> str:
    return "\n".join(f"{sid}: {s['name']} — {s['look']} — {', '.join(s['industries'][:4])}; modes {'/'.join(s['modes'])}" for sid, s in v2.styles.items())


def schema_menu(lib: Library) -> str:
    return "\n".join(f"{k}: {lib.catalog[k]['name']} [{lib.catalog[k]['family']}] — {lib.catalog[k]['best_for']}" for k in body_schemas(lib))


def body_recipe(lib: Library, industry: str) -> str:
    """The industry recipe without nav/hero/footer slots (code owns those now)."""
    keep = [ln for ln in context.page_recipe(lib, industry).splitlines()
            if not any(t in ln for t in ("HERO-", "NAV-", "FOOTER-")) or ln.startswith("R")]
    return "\n".join(keep)


def _group(schema: str) -> str:
    return next((g for g in GROUPS if schema.startswith(g)), schema)


def check_art(data: Any, lib: Library, v2: V2Library, brief: Brief) -> tuple[ArtDirection | None, list[str]]:
    try:
        art = ArtDirection.model_validate(data)
    except ValidationError as exc:
        return None, [f"{'.'.join(map(str, e['loc'])) or 'root'}: {e['msg']}" for e in exc.errors()]
    out: list[str] = []
    styles = [f.style for f in art.style_fit]
    out += [f"style_fit: unknown style {s}" for s in styles if s not in v2.styles]
    if len(set(styles)) != 4:
        out.append("style_fit: the four styles must be distinct")
    if brief.mode_preference != "any":
        out += [f"style_fit: {s} has no {brief.mode_preference} mode" for s in styles if s in v2.styles and brief.mode_preference not in v2.styles[s]["modes"]]
    allowed = set(body_schemas(lib))
    keys = [s.key for s in art.sections]
    out += [f"sections: duplicate key {k}" for k in sorted({k for k in keys if keys.count(k) > 1})]
    out += [f"sections: 'hero', 'nav' and 'footer' are reserved keys" for k in keys if k in ("hero", "nav", "footer")][:1]
    out += [f"sections.{s.key}: unknown schema {s.schema_}" for s in art.sections if s.schema_ not in allowed]
    schemas = [s.schema_ for s in art.sections]
    out += [f"sections: schema {x} used twice" for x in sorted({x for x in schemas if schemas.count(x) > 1})]
    out += [f"sections.{b.key}: same group as the previous section ({_group(b.schema_)})" for a, b in zip(art.sections, art.sections[1:]) if _group(a.schema_) == _group(b.schema_)]
    if art.sections and not art.sections[-1].schema_.startswith(("CTA-", "CONTACT-")):
        out.append("sections: the last section must be a CTA-* or CONTACT-* schema")
    if sum(s.surface == "accent" for s in art.sections) > MAX_ACCENT:
        out.append("sections: at most one accent surface")
    if sum(s.surface == "inverse" for s in art.sections) > MAX_INVERSE:
        out.append("sections: at most one inverse surface")
    return (None, out) if out else (art, [])


def run_design_director_v2(
    llm: LLM, lib: Library, v2: V2Library, brief: Brief, *, salt: str, recent: Sequence[Mapping[str, Any]] = (), feedback: Sequence[str] = (),
) -> tuple[PlanV2, dict[str, str], DNA, list[str]]:
    first, _, body = PROMPT_FILE.read_text(encoding="utf-8").partition("\n")
    prompt = Prompt("p2v2", first.removeprefix("#version:").strip(), body.strip())
    system = prompt.render(brief_json=context.brief_json(brief), style_menu=style_menu(v2), schema_menu=schema_menu(lib), page_recipe=body_recipe(lib, brief.industry))
    art = call_json(llm, stage="plan", system=system, user=context.with_feedback("Make the art direction.", feedback),
                    temperature=TEMPERATURE, check=lambda d: check_art(d, lib, v2, brief), error_code="plan_invalid")

    dna = sample_dna(brief, v2, salt=salt, recent=recent, llm_fit={f.style: f.fit for f in art.style_fit})
    assign_layouts(dna, v2, [{"key": s.key, "schema": s.schema_} for s in art.sections], recent=recent)
    tokens, notes = resolve_tokens_v2(dna, v2, brief)
    style = v2.styles[dna.style]
    plan = PlanV2(
        reasoning=art.reasoning,
        archetype=style["legacy_archetype"],
        theme=Theme(accent=tokens["accent"], accent_2=tokens.get("accent-2"), font_pair=0, motion_level=dna.motion, mode=dna.mode),  # type: ignore[arg-type]
        nav=NavChoice(id=dna.nav, cta_label=art.nav_cta_label),
        footer=FooterChoice(id=dna.footer),
        pages=[PlanPage(slug="/", title=brief.business_name, sections=[
            PlanSection(key="hero", id=dna.hero, surface="base", intent="First impression: who this is for and the one action to take"),
            *[PlanSection(key=s.key, id=dna.layouts[s.key], surface=s.surface, intent=s.intent) for s in art.sections],
        ])],
        style=dna.to_json(),
    )
    return plan, tokens, dna, notes


def validate_plan_v2(plan: PlanV2, v2: V2Library) -> list[str]:
    """Replaces plan_rules.validate_plan for v2 plans (archetype allow-lists no longer apply)."""
    out: list[str] = []
    ids = [plan.nav.id, plan.footer.id, *[s.id for p in plan.pages for s in p.sections]]
    out += [f"unknown id {i}" for i in ids if i not in v2.catalog]
    if out:
        return out
    secs = plan.pages[0].sections
    if not secs[0].id.startswith("HERO-"):
        out.append("first section must be a hero")
    fams = [v2.catalog[s.id]["family"] for s in secs]
    out += [f"{secs[i].key}: repeats family '{fams[i]}' of the previous section" for i in range(1, len(secs)) if fams[i] == fams[i - 1]]
    return out


def voice_for(plan: PlanV2, v2: V2Library, lib: Library) -> str:
    """P3 `archetype_voice`: the style's voice if present (voices.json), else the legacy archetype voice."""
    import json
    voices_file = Path(__file__).resolve().parents[1] / "library" / "voices.json"
    voices = json.loads(voices_file.read_text(encoding="utf-8")) if voices_file.exists() else {}
    sid = (plan.style or {}).get("style")
    return voices.get(sid) or lib.copy_rules["voices"][plan.archetype]
