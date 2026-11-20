"""A dropped database connection must never reach a visitor as a raw 500, and a database outage must not flood the
worker's log. Both were seen on the first real run."""
from __future__ import annotations

import asyncio
import logging
from typing import Any

import asyncpg
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import SecretStr

import worker
from app.core.config import Settings, get_settings
from app.core.db import with_db_retry
from app.jobs.store import QuotaExceeded
from app.routers import guest

OWNER = "99999999-9999-9999-9999-999999999999"
JOB = "33333333-3333-3333-3333-333333333333"


def run(coro: Any) -> Any:
    return asyncio.run(coro)


class Flaky:
    """Fails with `error` for the first `failures` calls, then returns 'ok'."""

    def __init__(self, failures: int, error: Exception) -> None:
        self.calls, self.failures, self.error = 0, failures, error

    async def __call__(self) -> str:
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error
        return "ok"


@pytest.mark.parametrize(
    "error",
    [ConnectionResetError(64, "network name no longer available"), OSError("dns"), asyncpg.InterfaceError("closed"), asyncpg.PostgresConnectionError("lost")],
)
def test_one_connection_failure_is_retried_and_hidden(error: Exception) -> None:
    flaky = Flaky(1, error)
    assert run(with_db_retry(flaky, delay=0)) == "ok" and flaky.calls == 2


def test_two_connection_failures_become_a_clean_503() -> None:
    flaky = Flaky(5, ConnectionResetError())
    with pytest.raises(HTTPException) as err:
        run(with_db_retry(flaky, delay=0))
    assert err.value.status_code == 503 and err.value.detail["code"] == "unavailable"  # type: ignore[index]
    assert flaky.calls == 2  # exactly one retry, never a loop


def test_business_errors_are_never_retried_or_swallowed() -> None:
    for error in (QuotaExceeded(), ValueError("bug")):
        flaky = Flaky(5, error)
        with pytest.raises(type(error)):
            run(with_db_retry(flaky, delay=0))
        assert flaky.calls == 1


class DropOnceStore:
    def __init__(self, failures: int) -> None:
        self.flaky = Flaky(failures, ConnectionResetError(64, "gone"))

    async def create_guest_generation(self, *_a: Any, **_k: Any) -> tuple[str, str]:
        await self.flaky()
        return "p1", JOB


def client_for(store: DropOnceStore) -> TestClient:
    settings = Settings(_env_file=None, guest_owner_id=OWNER, guest_ip_salt=SecretStr("s"), turnstile_secret=SecretStr("t"))

    async def verify(*_a: Any) -> bool:
        return True

    app = FastAPI()
    app.include_router(guest.router)
    app.dependency_overrides[guest.get_store] = lambda: store
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[guest.get_verifier] = lambda: verify
    return TestClient(app, raise_server_exceptions=False)


BODY = {"request": "A boutique wedding photographer in Chennai", "turnstile_token": "tok"}


def test_guest_create_survives_one_dropped_connection() -> None:
    store = DropOnceStore(1)
    r = client_for(store).post("/v1/guest/generations", json=BODY)
    assert r.status_code == 202 and r.json()["job_id"] == JOB and store.flaky.calls == 2


def test_guest_create_answers_503_not_500_when_the_database_stays_down() -> None:
    r = client_for(DropOnceStore(9)).post("/v1/guest/generations", json=BODY)
    assert r.status_code == 503 and r.json()["detail"]["code"] == "unavailable"


# ---- worker ---------------------------------------------------------------------------------------------------


def test_backoff_schedule_doubles_then_caps() -> None:
    assert worker.backoff_delay(0) == worker.POLL_SECONDS
    assert [worker.backoff_delay(n) for n in (1, 2, 3, 4, 5, 6)] == [2, 4, 8, 16, 32, 60]
    assert worker.backoff_delay(50) == worker.BACKOFF_MAX_SECONDS


def test_claim_loop_backs_off_and_logs_one_traceback_per_outage(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    class Store:
        def __init__(self) -> None:
            self.calls = 0

        async def claim(self) -> None:
            self.calls += 1
            if self.calls <= 4:
                raise OSError("getaddrinfo failed")

    sleeps: list[float] = []
    stop = asyncio.Event()

    async def fake_sleep(_stop: asyncio.Event, seconds: float) -> None:
        sleeps.append(seconds)
        if len(sleeps) >= 6:
            stop.set()

    monkeypatch.setattr(worker, "_sleep_or_stop", fake_sleep)
    caplog.set_level(logging.INFO, logger="wb.worker")
    run(worker.claim_loop(Store(), None, lambda: None, stop))  # type: ignore[arg-type]
    assert sleeps[:4] == [2, 4, 8, 16]  # backing off while it fails
    assert sleeps[4] == worker.POLL_SECONDS  # back to normal polling once it recovers
    tracebacks = [r for r in caplog.records if r.exc_info]
    assert len(tracebacks) == 1  # not one per retry
    assert any("recovered after 4" in r.getMessage() for r in caplog.records)
