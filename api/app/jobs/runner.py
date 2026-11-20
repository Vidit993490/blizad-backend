"""Run one claimed job: generate the site in a thread while the event loop heartbeats and records stages."""
from __future__ import annotations

import asyncio
import logging
import threading
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from app.core.config import get_settings
from app.core.llm_log import record_usage
from app.jobs.store import ClaimedJob, JobStore
from app.pipeline.library import load_v2
from app.pipeline.llm import LLMUnavailable, StageError
from app.pipeline.orchestrator import GeneratedSite, generate_site

log = logging.getLogger("wb.worker")
HEARTBEAT_SECONDS = 30
JOB_TIMEOUT_SECONDS = 600
RECENT_STYLES = 40  # how many past looks the Style DNA sampler steers away from

type Generate = Callable[..., GeneratedSite]


def generate_single_page(
    llm: Any, request: str, on_stage: Callable[[str], None], *, salt: str = "", recent: Sequence[Mapping[str, Any]] = (),
) -> GeneratedSite:
    """The renderer builds one-page sites only, so the worker never plans more than one page.
    settings.style_engine picks the director: v2 (Style DNA, varied by `salt` + `recent`) or v1."""
    v2 = load_v2() if get_settings().style_engine == "v2" else None
    return generate_site(llm, request, on_stage=on_stage, single_page=True, v2=v2, salt=salt, recent=recent)


async def _recent_styles(store: JobStore) -> list[dict[str, Any]]:
    """Anti-repetition memory. Best effort: a failed read only costs variety, so it must never fail the build."""
    try:
        return await store.recent_styles(RECENT_STYLES)
    except Exception:
        log.exception("could not load recent styles; generating without memory")
        return []


def version_payload(site: GeneratedSite) -> dict[str, Any]:
    return {
        "brief": site.brief.model_dump(mode="json"),
        "plan": site.plan.model_dump(mode="json"),
        "content": site.content,
        "review": {
            "status": site.review_status,
            "regenerations": site.regenerations,
            "remaining": [i.model_dump(mode="json") for i in site.remaining_issues],
            "dropped_patches": list(site.dropped_patches),
        },
        "tokens": {
            "tokens": site.tokens.tokens,
            "theme": site.tokens.theme.model_dump(mode="json"),
            "seed": site.tokens.seed,
            "notes": site.tokens.notes,
        },
        "score": site.score,
    }


class JobAbandoned(Exception):
    """Raised inside the generation thread, at its next LLM call, once the job was reaped or timed out."""


class _StoppableLLM:
    """Refuses further model calls after `stop` is set, so an abandoned job stops spending tokens."""

    def __init__(self, inner: Any, stop: threading.Event):
        self._inner, self._stop = inner, stop

    def complete_json(self, **kw: Any) -> str:
        if self._stop.is_set():
            raise JobAbandoned
        reply: str = self._inner.complete_json(**kw)
        return reply


async def _heartbeat(store: JobStore, job_id: str, every: float, lost: asyncio.Event) -> None:
    while True:
        await asyncio.sleep(every)
        try:
            if not await store.heartbeat(job_id):  # the row is no longer running: the reaper took it back
                lost.set()
                return
        except Exception:  # a blip must not kill the heartbeat: the next tick retries
            log.exception("heartbeat failed for %s", job_id)


async def _stage_writer(store: JobStore, job_id: str, queue: asyncio.Queue[str]) -> None:
    while True:
        stage = await queue.get()
        try:
            await store.set_stage(job_id, stage)
        except Exception:
            log.exception("could not record stage %s for %s", stage, job_id)


async def run_job(
    store: JobStore,
    pool: Any,
    job: ClaimedJob,
    make_llm: Callable[[], Any],
    generate: Generate = generate_single_page,
    timeout: float = JOB_TIMEOUT_SECONDS,
    heartbeat_every: float = HEARTBEAT_SECONDS,
) -> str:
    """Returns 'handed_off', 'requeued', 'failed' or 'lost' (reaped while running). Never raises."""
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue[str] = asyncio.Queue()
    lost, stop = asyncio.Event(), threading.Event()
    background = [
        asyncio.create_task(_heartbeat(store, job.id, heartbeat_every, lost)),
        asyncio.create_task(_stage_writer(store, job.id, queue)),
    ]
    llm: Any = None
    work: asyncio.Future[GeneratedSite] | None = None
    try:
        llm = make_llm()
        recent = await _recent_styles(store)
        work = asyncio.ensure_future(
            asyncio.to_thread(
                generate,
                _StoppableLLM(llm, stop),
                job.request_text,
                on_stage=lambda s: loop.call_soon_threadsafe(queue.put_nowait, s),
                salt=job.id,  # unique per generation, so two identical briefs still get different looks
                recent=recent,
            )
        )
        lost_wait = asyncio.ensure_future(lost.wait())
        try:
            await asyncio.wait({work, lost_wait}, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
        finally:
            lost_wait.cancel()
        if lost.is_set() and not work.done():
            log.warning("job %s was reaped while running; abandoning it", job.id)
            return "lost"
        if not work.done():
            raise TimeoutError
        site = work.result()
        for t in background:  # stop stage writes before the hand-off so none can land after stage='render'
            t.cancel()
        await asyncio.gather(*background, return_exceptions=True)
        ok = await store.complete(job, version_payload(site), site.brief.business_name)
        return "handed_off" if ok else "lost"
    except JobAbandoned:
        return "lost"
    except StageError as e:
        return await store.fail(job, e.code, "; ".join(e.problems[:5]))
    except LLMUnavailable as e:
        log.warning("llm unavailable for %s: %s", job.id, e)
        return await store.fail(job, "llm_unavailable", "The AI provider is unavailable. Please try again.", retryable=True)
    except TimeoutError:
        return await store.fail(job, "timeout", f"Generation took longer than {int(timeout)} seconds.")
    except Exception:
        log.exception("job %s crashed", job.id)  # details stay in the log, not in the user-visible error
        return await store.fail(job, "build_failed", "Something went wrong while generating the site.", retryable=True)
    finally:
        stop.set()  # whatever the outcome, a thread still running must not make another model call
        for t in background:
            t.cancel()
        if work is not None and not work.done():
            work.add_done_callback(lambda f: f.cancelled() or f.exception())  # retrieve it: no "never retrieved" noise
        if llm is not None:
            try:
                await record_usage(pool, job.id, llm)
            except Exception:
                log.exception("could not record llm usage for %s", job.id)
