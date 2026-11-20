"""P2 Design Director: Brief -> Plan, then code overrides the theme (tokens.resolve_tokens)."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pydantic import ValidationError

from app.pipeline import context
from app.pipeline.library import Library
from app.pipeline.llm import LLM, call_json
from app.pipeline.plan_rules import validate_plan
from app.pipeline.schemas import Brief, Plan
from app.pipeline.tokens import ResolvedTokens, resolve_tokens, seed_for

TEMPERATURE = 0.4


def run_design_director(
    llm: LLM, lib: Library, brief: Brief, feedback: Sequence[str] = ()
) -> tuple[Plan, ResolvedTokens]:
    system = lib.prompts["p2"].render(
        brief_json=context.brief_json(brief),
        variation_seed=str(seed_for(brief)),
        archetype_matrix=context.archetype_matrix(lib),
        archetype_summaries=context.archetype_summaries(lib),
        catalog_lines=context.catalog_lines(lib),
        page_recipe=context.page_recipe(lib, brief.industry),
    )

    def check(data: Any) -> tuple[Plan | None, list[str]]:
        try:
            plan = Plan.model_validate(data)
        except ValidationError as exc:
            return None, [f"{'.'.join(map(str, e['loc'])) or 'root'}: {e['msg']}" for e in exc.errors()]
        violations = validate_plan(plan, lib, single_page=len(brief.pages) == 1)
        return (None, violations) if violations else (plan, [])

    plan = call_json(llm, stage="plan", system=system, user=context.with_feedback("Make the plan.", feedback), temperature=TEMPERATURE, check=check, error_code="plan_invalid")
    resolved = resolve_tokens(brief, plan, lib)
    return plan.model_copy(update={"theme": resolved.theme}), resolved
