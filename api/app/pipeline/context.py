"""Turns library data into the text blocks that fill each prompt's {{placeholders}}.

The model only ever sees the slice it needs (01-orchestrator: never inject the whole library).
"""
from __future__ import annotations

import json
import re
from collections.abc import Sequence

from app.pipeline.library import Library
from app.pipeline.schemas import Brief, Plan


def sanitize_request(text: str) -> str:
    """The user's text is quoted data inside a triple-quoted block; it must not be able to close it."""
    return text.replace('"""', "'''").strip()


def archetype_matrix(lib: Library) -> str:
    rows = [f"{industry}: {' > '.join(top3)}" for industry, top3 in lib.matrix["top3_by_industry"].items()]
    profiles = [f"{a}: {json.dumps(p)}" for a, p in lib.matrix["personality_profiles"].items()]
    return "TOP-3 BY INDUSTRY (first = default)\n" + "\n".join(rows) + "\n\nPERSONALITY PROFILES (tie-break: smallest total difference)\n" + "\n".join(profiles)


def archetype_summaries(lib: Library) -> str:
    lines = []
    for aid, arch in lib.archetypes.items():
        look = lib.matrix["looks"][aid]
        allowed = arch["allowed"]
        variant = "light variant" if "lightVariant" in arch else "dark variant" if "darkVariant" in arch else "no variant"
        lines.append(
            f"{aid} ({look['name']}): {look['look']}. Native mode {arch['mode']} ({variant}); motion default "
            f"{arch['motionDefault']}; nav {', '.join(allowed['nav'])}; hero {', '.join(allowed['hero'])}; "
            f"footer {', '.join(allowed['footer'])}."
        )
    return "\n".join(lines)


def catalog_lines(lib: Library) -> str:
    out = []
    for entry_id, e in lib.catalog.items():
        letters = ",".join(a[0] for a in e["archetypes"])
        out.append(f"{entry_id}: {e['name']} [{e['family']}] — {e['best_for']} — archetypes {letters}")
    return "\n".join(out)


def page_recipe(lib: Library, industry: str) -> str:
    blocks = []
    for rid in lib.recipes["industry_to_recipe"][industry]:
        recipe = lib.recipes["recipes"][rid]
        lines = [f"{rid} · {recipe['title']}"]
        for slot in recipe["slots"]:
            marks = (" (opt)" if slot["optional"] else "") + (f" [{slot['surface']}]" if slot["surface"] else "")
            lines.append(f"  {slot['slot']}: {' | '.join(slot['options'])}{marks}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


_SAME_AS = re.compile(r"same as ([A-Z]+-\d+)")


def resolved_props(lib: Library, entry_id: str) -> str:
    """The props spec P3 must fill. Layouts that share a schema say only "same as X" (all 52 v2 layouts, and v1 WORK-04);
    follow the reference like props.parse_props does, or the copywriter is left guessing the fields."""
    props: str = lib.catalog[entry_id]["props"]
    seen = {entry_id}
    while (ref := _SAME_AS.fullmatch(props.strip())) and ref.group(1) in lib.catalog and ref.group(1) not in seen:
        seen.add(ref.group(1))
        props = lib.catalog[ref.group(1)]["props"]
    return props


def section_schemas(lib: Library, plan: Plan) -> str:
    lines = []
    for key, entry_id in plan.section_ids().items():
        entry = lib.catalog[entry_id]
        lines.append(f"- {key} ({entry_id}, {entry['component']}): {resolved_props(lib, entry_id)}")
    return "\n".join(lines)


def copy_rules_text(lib: Library) -> str:
    r = lib.copy_rules
    parts = [
        "LAWS\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(r["laws"], 1)),
        "BANNED (never use): " + ", ".join(r["banned"]),
        "HEADLINE FORMULAS\n" + "\n".join(f"- {x}" for x in r["headline_formulas"]),
        "EMPHASIS: " + r["emphasis"],
        "SECTION SPECS\n" + "\n".join(f"- {x}" for x in r["section_specs"]),
        "SAMPLE CONTENT POLICY\n" + "\n".join(f"- {x}" for x in r["sample_policy"]),
        "IMAGES: " + r["image_prompt"],
    ]
    return "\n\n".join(parts)


MAX_FEEDBACK_LINES, MAX_FEEDBACK_LINE_CHARS = 15, 200


def with_feedback(user: str, feedback: Sequence[str]) -> str:
    """Append the reviewer's complaints to a stage's user message when it is being regenerated."""
    if not feedback:
        return user
    lines = "\n".join(f"- {line[:MAX_FEEDBACK_LINE_CHARS]}" for line in feedback[:MAX_FEEDBACK_LINES])
    return f"{user}\n\nA previous attempt was rejected by the quality review. Fix every point below and keep everything else:\n{lines}"


def brief_json(brief: Brief) -> str:
    return brief.model_dump_json(indent=None)


def plan_json(plan: Plan) -> str:
    return plan.model_dump_json(indent=None)
