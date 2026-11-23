"""Persist the OpenRouter client's per-call usage to wb_llm_calls (token counts only, never prompts)."""
from __future__ import annotations

import asyncpg

from app.core.llm import OpenRouterLLM

# Bump when any prompts/*.txt changes, so a regression can be traced to a prompt edit.
PROMPT_VERSION = "1"


async def record_usage(pool: asyncpg.Pool, job_id: str, llm: OpenRouterLLM) -> int:
    """Write every call the client has made so far. Returns the number of rows written."""
    rows = [
        (job_id, u.stage, u.model or llm.model, PROMPT_VERSION, u.prompt_tokens, u.completion_tokens, round(u.seconds * 1000))
        for u in llm.usage
    ]
    if not rows:
        return 0
    async with pool.acquire() as conn:
        await conn.executemany(
            "insert into wb_llm_calls (job_id, stage, model, prompt_version, tokens_in, tokens_out, latency_ms) "
            "values ($1::uuid, $2, $3, $4, $5, $6, $7)",
            rows,
        )
    return len(rows)
