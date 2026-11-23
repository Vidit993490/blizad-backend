"""OpenRouter client behind the pipeline's `LLM` protocol (OpenAI SDK, JSON mode, bounded retries)."""
from __future__ import annotations

import os
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI, RateLimitError

from app.pipeline.llm import LLMUnavailable

BASE_URL = "https://openrouter.ai/api/v1"
MAX_ATTEMPTS = 3
TIMEOUT_SECONDS = 120.0
MAX_OUTPUT_TOKENS = 8000


@dataclass
class Usage:
    stage: str
    prompt_tokens: int
    completion_tokens: int
    seconds: float
    model: str = ""  # the model this call actually went to (stage overrides make it differ per call)


@dataclass
class OpenRouterLLM:
    api_key: str
    model: str = "openai/gpt-4.1"
    # Per-stage overrides, e.g. {"intake": "openai/gpt-4.1-mini"}. A stage not listed uses `model`.
    stage_models: dict[str, str] = field(default_factory=dict)
    max_total_tokens: int = 400_000  # per-instance ceiling: a runaway loop cannot spend without bound
    sleep: Callable[[float], None] = time.sleep
    usage: list[Usage] = field(default_factory=list)
    _client: OpenAI | None = None

    def __post_init__(self) -> None:
        if not self.api_key:
            raise LLMUnavailable("OPENROUTER_API_KEY is not set")
        self._client = OpenAI(api_key=self.api_key, base_url=BASE_URL, timeout=TIMEOUT_SECONDS, max_retries=0)

    @property
    def total_tokens(self) -> int:
        return sum(u.prompt_tokens + u.completion_tokens for u in self.usage)

    def model_for(self, stage: str) -> str:
        return self.stage_models.get(stage) or self.model

    def complete_json(self, *, stage: str, system: str, user: str, temperature: float) -> str:
        if self.total_tokens >= self.max_total_tokens:
            raise LLMUnavailable(f"token ceiling reached ({self.total_tokens}/{self.max_total_tokens})")
        assert self._client is not None
        model = self.model_for(stage)
        last: Exception | None = None
        for attempt in range(MAX_ATTEMPTS):
            started = time.monotonic()
            try:
                r = self._client.chat.completions.create(
                    model=model,
                    temperature=temperature,
                    max_tokens=MAX_OUTPUT_TOKENS,
                    response_format={"type": "json_object"},
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                )
            except (RateLimitError, APIConnectionError, APITimeoutError) as e:
                last = e
            except APIStatusError as e:
                if e.status_code < 500:
                    raise LLMUnavailable(f"{stage}: provider rejected the request ({e.status_code})") from e
                last = e
            else:
                text = r.choices[0].message.content or ""
                u = r.usage
                self.usage.append(Usage(stage, u.prompt_tokens if u else 0, u.completion_tokens if u else 0,
                                        time.monotonic() - started, model))
                return text
            if attempt < MAX_ATTEMPTS - 1:
                self.sleep(2.0 * 2**attempt)
        raise LLMUnavailable(f"{stage}: provider unavailable after {MAX_ATTEMPTS} attempts ({type(last).__name__})")


def from_env() -> OpenRouterLLM:
    from dotenv import load_dotenv

    load_dotenv()
    return OpenRouterLLM(
        os.environ.get("OPENROUTER_API_KEY", ""),
        os.environ.get("OPENROUTER_MODEL", "openai/gpt-4.1"),
        stage_models=stage_models_from({s: os.environ.get(f"OPENROUTER_MODEL_{s.upper()}") for s in STAGES}),
    )


STAGES = ("intake", "plan", "copy", "review")


def stage_models_from(raw: dict[str, str | None]) -> dict[str, str]:
    """Drop unset/blank overrides so those stages fall back to the default model."""
    return {k: v.strip() for k, v in raw.items() if v and v.strip()}
