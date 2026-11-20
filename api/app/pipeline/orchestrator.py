"""generate_site: P1 -> P2 -> P3 -> P5, regenerating the failing step once if the review rejects the site.

Rendering comes in Phase 4. A site that still fails review after MAX_REGENERATIONS is never returned:
the caller gets a coded `quality_failed` StageError with the unresolved issues.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

from app.pipeline.copywriter import run_copywriter
from app.pipeline.design_director import run_design_director
from app.pipeline.director_v2 import run_design_director_v2
from app.pipeline.intake import run_intake
from app.pipeline.library import Library, load_library, load_library_v2
from app.pipeline.llm import LLM, StageError
from app.pipeline.qa import Issue
from app.pipeline.reviewer import run_review
from app.pipeline.schemas import Brief, Plan
from app.pipeline.style_dna import V2Library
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
    v2: V2Library | None = None,
    salt: str = "",
    recent: Sequence[Mapping[str, Any]] = (),
) -> GeneratedSite:
    """`single_page` forces a one-page site whatever the intake guessed (the public tool and the renderer are single-page).

    With `v2` (the Style DNA library) P2 runs the v2 director: the LLM plans the story, code picks the look from `salt`
    (unique per generation) while steering away from `recent` looks. Without it, the v1 path runs unchanged."""
    lib = lib or (load_library() if v2 is None else load_library_v2())
    on_stage("intake")
    brief = run_intake(llm, lib, user_request)
    if single_page:
        brief = brief.model_copy(update={"pages": ["home"]})
    on_stage("plan")
    plan, tokens = _direct(llm, lib, brief, v2, salt, recent)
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
            plan, tokens = _direct(llm, lib, brief, v2, salt, recent, feedback)
        on_stage("copy")
        content = run_copywriter(llm, lib, brief, plan, feedback)
    raise AssertionError("unreachable: the loop returns or raises on its last iteration")


def _direct(
    llm: LLM, lib: Library, brief: Brief, v2: V2Library | None, salt: str, recent: Sequence[Mapping[str, Any]],
    feedback: Sequence[str] = (),
) -> tuple[Plan, ResolvedTokens]:
    """P2 through the engine in use: v1 (archetype director) when `v2` is None, else the Style DNA director."""
    if v2 is None:
        return run_design_director(llm, lib, brief, feedback)
    plan, tokens, _, notes = run_design_director_v2(llm, lib, v2, brief, salt=salt, recent=recent, feedback=feedback)
    return plan, ResolvedTokens(tokens=tokens, theme=plan.theme, seed=0, notes=notes)
