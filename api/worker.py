"""Worker entrypoint: `python worker.py`. Claims queued jobs, runs the pipeline, reaps stale jobs."""
from __future__ import annotations

import asyncio
import logging
import signal
from collections.abc import Callable
from typing import Any

import asyncpg

from app.core.config import get_settings
from app.core.db import create_pool
from app.core.llm import OpenRouterLLM
from app.jobs.runner import run_job
from app.jobs.store import JobStore

log = logging.getLogger("wb.worker")
POLL_SECONDS = 2.0
REAP_EVERY_SECONDS = 60.0
BACKOFF_MAX_SECONDS = 60.0


def backoff_delay(failures: int) -> float:
    """Seconds to wait after `failures` consecutive errors: 2, 4, 8 ... capped at a minute. 0 failures = normal polling."""
    if failures <= 0:
        return POLL_SECONDS
    return float(min(BACKOFF_MAX_SECONDS, POLL_SECONDS * 2 ** (failures - 1)))


async def _sleep_or_stop(stop: asyncio.Event, seconds: float) -> None:
    try:
        await asyncio.wait_for(stop.wait(), seconds)
    except TimeoutError:
        pass


async def claim_loop(store: JobStore, pool: asyncpg.Pool, make_llm: Callable[[], Any], stop: asyncio.Event) -> None:
    failures = 0
    while not stop.is_set():
        try:
            job = await store.claim()
            if failures:
                log.info("claim recovered after %d failed attempt(s)", failures)
            failures = 0
        except Exception as exc:
            failures += 1
            if failures == 1:
                log.exception("claim failed")  # one full traceback per outage, then one short line per retry
            else:
                log.warning("claim still failing (%d in a row): %s: %s", failures, type(exc).__name__, exc)
            await _sleep_or_stop(stop, backoff_delay(failures))
            continue
        if job is None:
            await _sleep_or_stop(stop, POLL_SECONDS)
            continue
        log.info("job %s claimed (attempt %d)", job.id, job.attempts)
        result = await run_job(store, pool, job, make_llm)
        log.info("job %s -> %s", job.id, result)


async def reap_loop(store: JobStore, stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            requeued, failed = await store.reap()
            if requeued or failed:
                log.warning("reaper: %d requeued, %d failed", requeued, failed)
        except Exception:
            log.exception("reaper failed")
        await _sleep_or_stop(stop, REAP_EVERY_SECONDS)


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    settings = get_settings()
    pool = await create_pool(settings)
    store = JobStore(pool)
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:  # Windows event loops: Ctrl+C raises KeyboardInterrupt instead
            pass

    def make_llm() -> OpenRouterLLM:
        return OpenRouterLLM(settings.openrouter_api_key.get_secret_value(), settings.openrouter_model,
                         stage_models=settings.stage_models)

    log.info("worker started: concurrency=%d", settings.worker_concurrency)
    try:
        await asyncio.gather(
            reap_loop(store, stop),
            *(claim_loop(store, pool, make_llm, stop) for _ in range(settings.worker_concurrency)),
        )
    finally:  # SIGTERM: claim loops finish the job in hand, then exit
        await pool.close()


if __name__ == "__main__":
    asyncio.run(main())
