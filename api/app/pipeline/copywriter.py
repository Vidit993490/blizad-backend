"""P3 Copywriter: Brief + Plan -> content keyed by section key, validated per section."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from app.pipeline import context
from app.pipeline.director_v2 import voice_for
from app.pipeline.library import Library, load_v2
from app.pipeline.llm import LLM, call_json
from app.pipeline.schemas import Brief, Plan, validate_content

TEMPERATURE = 0.8


def run_copywriter(
    llm: LLM, lib: Library, brief: Brief, plan: Plan, feedback: Sequence[str] = ()
) -> dict[str, Any]:
    system = lib.prompts["p3"].render(
        brief_json=context.brief_json(brief),
        plan_json=context.plan_json(plan),
        section_schemas=context.section_schemas(lib, plan),
        copy_rules=context.copy_rules_text(lib),
        archetype_voice=voice_for(plan, load_v2(), lib) if plan.style else lib.copy_rules["voices"][plan.archetype],
    )
    return call_json(
        llm, stage="copy", system=system, user=context.with_feedback("Write the content.", feedback), temperature=TEMPERATURE,
        check=lambda data: validate_content(plan, data, lib),
    )
