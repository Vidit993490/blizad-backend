"""The only seam between the pipeline and a language model.

`LLM` is a one-method protocol, so tests plug in a fake and production plugs in an
OpenRouter client (Step 1). `call_json` owns the pack's rule: validate every response and
retry exactly once with the validation error appended.
"""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any, Protocol

MAX_ATTEMPTS = 2
MAX_PROBLEMS_IN_RETRY = 20


class LLM(Protocol):
    def complete_json(self, *, stage: str, system: str, user: str, temperature: float) -> str:
        """Return the model's raw text, which must be a json object. Raise LLMUnavailable on transport failure."""
        ...


class LLMUnavailable(RuntimeError):
    """Transport-level failure (timeout, 429/5xx after backoff). Retryable by the job queue."""


class StageError(RuntimeError):
    """A stage produced invalid output twice. `code` is the error taxonomy shown to the UI."""

    def __init__(self, code: str, stage: str, problems: list[str]):
        super().__init__(f"{stage}: {code}: " + "; ".join(problems[:5]))
        self.code, self.stage, self.problems = code, stage, problems


type Check[T] = Callable[[Any], tuple[T | None, list[str]]]


def call_json[T](
    llm: LLM, *, stage: str, system: str, user: str, temperature: float, check: Check[T], error_code: str = "llm_invalid"
) -> T:
    prompt_user, problems = user, []
    for _ in range(MAX_ATTEMPTS):
        raw = llm.complete_json(stage=stage, system=system, user=prompt_user, temperature=temperature)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            result, problems = None, [f"output is not valid json ({exc.msg})"]
        else:
            result, problems = check(data)
        if result is not None:
            return result
        listed = "\n".join(f"- {p}" for p in problems[:MAX_PROBLEMS_IN_RETRY])
        prompt_user = f"{user}\n\nYour previous output failed validation:\n{listed}\nReturn corrected json only."
    raise StageError(error_code, stage, problems)
