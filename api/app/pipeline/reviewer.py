"""P5 Reviewer + the bounded fix loop (max 2 passes).

Loop per pass: automated checks -> apply their deterministic fixes in code -> P5 for judgement
calls -> apply P5 patches that survive validation -> re-check. Score bands (12-qa-antislop):
>= 85 ship, 70-84 patch, < 70 regenerate the failing step.
"""
from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError

from app.pipeline import context
from app.pipeline.library import Library
from app.pipeline.llm import LLM, call_json
from app.pipeline.patching import PatchRejected, apply_patch
from app.pipeline.qa import Issue, run_automated_checks
from app.pipeline.schemas import Brief, Plan, validate_content

TEMPERATURE = 0.1
MAX_PASSES = 2
SHIP_SCORE, PATCH_SCORE = 85, 70
Verdict = Literal["ship", "patch", "regenerate"]


class ReviewIssue(BaseModel):
    severity: Literal["high", "medium", "low"]
    path: str
    problem: str
    fix: Any = None


class Review(BaseModel):
    score: int = Field(ge=0, le=100)
    issues: list[ReviewIssue] = []
    verdict: Verdict


def effective_verdict(review: Review) -> Verdict:
    """The pack's rules applied in code, so a model that mislabels its own verdict cannot ship a bad site."""
    if review.score < PATCH_SCORE:
        return "regenerate"
    if any(i.severity == "high" for i in review.issues) or review.score < SHIP_SCORE:
        return "patch"
    return "ship"


@dataclass
class ReviewOutcome:
    plan: Plan
    content: dict[str, Any]
    score: int
    status: Literal["shipped", "patched", "regenerate"]
    remaining: list[Issue] = field(default_factory=list)
    dropped_patches: list[str] = field(default_factory=list)
    passes: int = 0
    failing_step: Literal["plan", "copy"] | None = None
    review_issues: list[ReviewIssue] = field(default_factory=list)

    def feedback(self) -> list[str]:
        """What a regenerated step must fix: its score plus every unresolved lint or reviewer issue above 'low'."""
        lines = [f"review score {self.score}/100"]
        unresolved: list[Issue | ReviewIssue] = [*self.remaining, *self.review_issues]
        lines += [f"{i.path}: {i.problem}" for i in unresolved if i.severity != "low"]
        return list(dict.fromkeys(lines))


def _check_review(data: Any) -> tuple[Review | None, list[str]]:
    try:
        return Review.model_validate(data), []
    except ValidationError as exc:
        return None, [f"{'.'.join(map(str, e['loc'])) or 'root'}: {e['msg']}" for e in exc.errors()]


def _rooted(pointer: str, content: dict[str, Any]) -> str:
    """The pack's P5 prompt names no root, so a real model addresses copy by section key ('/hero/lead').
    Map that to '/content/hero/lead'. Only an exact, existing content key is rewritten, so '/plan',
    '/tokens' and unknown paths are left alone (and still rejected by the patcher)."""
    first = pointer.lstrip("/").split("/", 1)[0]
    if first in content and first not in ("plan", "content", "tokens"):
        return "/content/" + pointer.lstrip("/")
    return pointer


def _apply(plan: Plan, content: dict[str, Any], lib: Library, patches: list[tuple[str, Any]]) -> tuple[Plan, dict[str, Any], list[str]]:
    """Apply patches one at a time; keep each only if plan rules and content schemas still hold."""
    dropped: list[str] = []
    for pointer, value in patches:
        pointer = _rooted(pointer, content)
        doc = {"plan": plan.model_dump(mode="json"), "content": content}
        try:
            patched = apply_patch(doc, pointer, value)
            new_plan = Plan.model_validate(patched["plan"])
            clean, problems = validate_content(new_plan, patched["content"], lib)
        except (PatchRejected, ValidationError) as exc:
            dropped.append(f"{pointer}: {exc}")
            continue
        if clean is None:
            dropped.append(f"{pointer}: breaks content schema ({problems[0]})")
            continue
        plan, content = new_plan, clean
    return plan, content, dropped


def _failing_step(issues: Sequence[Issue | ReviewIssue]) -> Literal["plan", "copy"]:
    return "plan" if any(i.path.startswith("/plan") for i in issues) else "copy"


def run_review(
    llm: LLM, lib: Library, brief: Brief, plan: Plan, content: dict[str, Any], tokens: dict[str, str]
) -> ReviewOutcome:
    dropped: list[str] = []
    score, patched = 100, False
    status: Literal["shipped", "patched", "regenerate"]
    review_issues: list[ReviewIssue] = []
    for n in range(1, MAX_PASSES + 1):
        issues = run_automated_checks(brief, plan, content, tokens, lib)
        deterministic = [(i.path, i.fix) for i in issues if i.fix is not None]
        if deterministic:
            plan, content, d = _apply(plan, content, lib, deterministic)
            dropped += d
            patched = patched or len(d) < len(deterministic)
            issues = run_automated_checks(brief, plan, content, tokens, lib)
        system = lib.prompts["p5"].render(
            brief_json=context.brief_json(brief), plan_json=context.plan_json(plan),
            content_json=_content_json(content), qa_checklist=lib.qa_checklist,
            lint_results=_lint_json(issues),
        )
        review = call_json(llm, stage="review", system=system, user="Review.", temperature=TEMPERATURE, check=_check_review)
        score, verdict, review_issues = review.score, effective_verdict(review), review.issues
        high_lint = [i for i in issues if i.severity == "high"]
        if verdict == "ship" and not high_lint:
            return ReviewOutcome(plan, content, score, "patched" if patched else "shipped", issues, dropped, n, review_issues=review_issues)
        if verdict == "regenerate":
            return ReviewOutcome(plan, content, score, "regenerate", issues, dropped, n, _failing_step([*issues, *review.issues]), review_issues)
        patches = [(i.path, i.fix) for i in review.issues if i.fix is not None]
        plan, content, d = _apply(plan, content, lib, patches)
        dropped += d
        patched = patched or len(d) < len(patches)
    remaining = run_automated_checks(brief, plan, content, tokens, lib)
    still_high = [i for i in remaining if i.severity == "high"]
    status = "regenerate" if still_high else ("patched" if patched else "shipped")
    return ReviewOutcome(plan, content, score, status, remaining, dropped, MAX_PASSES, _failing_step(still_high) if still_high else None, review_issues)


def _content_json(content: dict[str, Any]) -> str:
    return json.dumps(content, ensure_ascii=False, separators=(",", ":"))


def _lint_json(issues: list[Issue]) -> str:
    return json.dumps([i.model_dump(exclude_none=True) for i in issues], ensure_ascii=False)
