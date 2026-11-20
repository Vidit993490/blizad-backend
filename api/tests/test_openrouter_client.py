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
