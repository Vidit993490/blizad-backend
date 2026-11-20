"""P1 Intake: free-text request -> Brief."""
from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.pipeline.context import sanitize_request
from app.pipeline.library import Library
from app.pipeline.llm import LLM, call_json
from app.pipeline.schemas import Brief

TEMPERATURE = 0.2


def _check(data: Any) -> tuple[Brief | None, list[str]]:
    try:
        return Brief.model_validate(data), []
    except ValidationError as exc:
        return None, [f"{'.'.join(map(str, e['loc'])) or 'root'}: {e['msg']}" for e in exc.errors()]


def run_intake(llm: LLM, lib: Library, user_request: str) -> Brief:
    system = lib.prompts["p1"].render(user_request=sanitize_request(user_request))
    return call_json(llm, stage="intake", system=system, user="Extract the brief as json.", temperature=TEMPERATURE, check=_check)
