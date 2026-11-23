"""OpenRouterLLM retry, error mapping and token ceiling, with the SDK client replaced by a stub."""
from types import SimpleNamespace

import httpx
import pytest
from openai import APIConnectionError, APIStatusError

from app.core.llm import MAX_ATTEMPTS, OpenRouterLLM
from app.pipeline.llm import LLMUnavailable


def reply(text="{}", p=10, c=5):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))],
                           usage=SimpleNamespace(prompt_tokens=p, completion_tokens=c))


def status_error(code):
    req = httpx.Request("POST", "https://x")
    return APIStatusError("boom", response=httpx.Response(code, request=req), body=None)


def make(outcomes, **kw):
    sleeps = []
    llm = OpenRouterLLM("k", sleep=sleeps.append, **kw)
    it = iter(outcomes)

    def create(**_):
        o = next(it)
        if isinstance(o, Exception):
            raise o
        return o

    llm._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return llm, sleeps


def call(llm):
    return llm.complete_json(stage="plan", system="s", user="u", temperature=0.4)


def test_missing_key_is_unavailable_not_a_crash_later():
    with pytest.raises(LLMUnavailable):
        OpenRouterLLM("")


def test_success_records_usage():
    llm, _ = make([reply('{"a":1}')])
    assert call(llm) == '{"a":1}' and llm.total_tokens == 15 and llm.usage[0].stage == "plan"


def test_server_errors_back_off_then_succeed():
    llm, sleeps = make([status_error(503), APIConnectionError(request=httpx.Request("POST", "https://x")), reply()])
    assert call(llm) == "{}" and sleeps == [2.0, 4.0]


def test_persistent_failure_raises_unavailable_after_bounded_attempts():
    llm, sleeps = make([status_error(500)] * MAX_ATTEMPTS)
    with pytest.raises(LLMUnavailable):
        call(llm)
    assert len(sleeps) == MAX_ATTEMPTS - 1


def test_client_errors_are_not_retried():
    llm, sleeps = make([status_error(401), reply()])
    with pytest.raises(LLMUnavailable, match="401"):
        call(llm)
    assert sleeps == []


def test_token_ceiling_stops_further_calls():
    llm, _ = make([reply(p=60, c=60), reply()], max_total_tokens=100)
    call(llm)
    with pytest.raises(LLMUnavailable, match="ceiling"):
        call(llm)


def test_stage_models_route_per_call_and_usage_records_the_real_model():
    sent = []
    llm = OpenRouterLLM("k", model="big", stage_models={"intake": "small"}, sleep=lambda _: None)

    def create(**kw):
        sent.append(kw["model"])
        return reply()

    llm._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    for stage in ("intake", "plan"):
        llm.complete_json(stage=stage, system="s", user="u", temperature=0.4)
    assert sent == ["small", "big"]
    assert [(u.stage, u.model) for u in llm.usage] == [("intake", "small"), ("plan", "big")]


def test_blank_overrides_fall_back_to_default_model():
    from app.core.config import Settings
    from app.core.llm import stage_models_from

    assert stage_models_from({"intake": " ", "plan": None, "copy": "m "}) == {"copy": "m"}
    s = Settings(_env_file=None, openrouter_model_plan="openai/gpt-4.1-mini", openrouter_model_review="")
    assert s.stage_models == {"plan": "openai/gpt-4.1-mini"}
    assert Settings(_env_file=None).stage_models == {}


def test_record_usage_writes_each_calls_own_model():
    import asyncio

    from app.core.llm import Usage
    from app.core.llm_log import record_usage

    rows: list = []

    class Conn:
        async def executemany(self, _sql, r):
            rows.extend(r)

    class Acq:
        async def __aenter__(self):
            return Conn()

        async def __aexit__(self, *_):
            return False

    pool = SimpleNamespace(acquire=lambda: Acq())
    llm = SimpleNamespace(model="big", usage=[Usage("intake", 1, 2, 0.1, "small"), Usage("plan", 1, 2, 0.1)])
    assert asyncio.run(record_usage(pool, "j", llm)) == 2
    assert [r[2] for r in rows] == ["small", "big"]
