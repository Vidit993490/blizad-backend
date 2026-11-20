"""generate_site: P1 -> P2 -> P3 -> P5, regenerating the failing step once if the review rejects the site.

Rendering comes in Phase 4. A site that still fails review after MAX_REGENERATIONS is never returned:
the caller gets a coded `quality_failed` StageError with the unresolved issues.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal

from app.pipeline.copywriter import run_copywriter
from app.pipeline.design_director import run_design_director
from app.pipeline.intake import run_intake
from app.pipeline.library import Library, load_library
from app.pipeline.llm import LLM, StageError
from app.pipeline.qa import Issue
from app.pipeline.reviewer import run_review
from app.pipeline.schemas import Brief, Plan
from app.pipeline.tokens import ResolvedTokens

MAX_REGENERATIONS = 1


@dataclass(frozen=True)
class GeneratedSite:
    brief: Brief
    plan: Plan
    tokens: ResolvedTokens
    content: dict[str, Any]
    score: int
    review_status: Literal["shipped", "patched"]
    regenerations: int = 0
    remaining_issues: tuple[Issue, ...] = ()
    dropped_patches: tuple[str, ...] = ()


def generate_site(
    llm: LLM,
    user_request: str,
    *,
    lib: Library | None = None,
    on_stage: Callable[[str], None] = lambda _: None,
    single_page: bool = False,
) -> GeneratedSite:
    """`single_page` forces a one-page site whatever the intake guessed (the public tool and the renderer are single-page)."""
    lib = lib or load_library()
    on_stage("intake")
    brief = run_intake(llm, lib, user_request)
    if single_page:
        brief = brief.model_copy(update={"pages": ["home"]})
    on_stage("plan")
    plan, tokens = run_design_director(llm, lib, brief)
    on_stage("copy")
    content = run_copywriter(llm, lib, brief, plan)

    for regenerations in range(MAX_REGENERATIONS + 1):
        on_stage("review")
        outcome = run_review(llm, lib, brief, plan, content, tokens.tokens)
        if outcome.status != "regenerate":
            return GeneratedSite(
                brief, outcome.plan, tokens, outcome.content, outcome.score, outcome.status,
                regenerations, tuple(outcome.remaining), tuple(outcome.dropped_patches),
            )
        feedback = outcome.feedback()
        if regenerations == MAX_REGENERATIONS:
            raise StageError("quality_failed", "review", feedback)
        plan = outcome.plan  # keep the reviewer's accepted patches; only the failing step is redone
        if outcome.failing_step == "plan":
            on_stage("plan")
            plan, tokens = run_design_director(llm, lib, brief, feedback)
        on_stage("copy")
        content = run_copywriter(llm, lib, brief, plan, feedback)
    raise AssertionError("unreachable: the loop returns or raises on its last iteration")
