"""Queue a 'Try another look' render for a finished job: shared by the signed-in and guest routes."""
from __future__ import annotations

import logging
import uuid
from typing import Any

from app.jobs.store import JobStore
from app.pipeline.library import load_library_v2, load_v2
from app.pipeline.restyle import RestyleInvalid, restyle_version

log = logging.getLogger("wb.restyle")
RECENT_STYLES = 40
ATTEMPTS = 3  # a draw that fails validation is retried with a fresh salt; it never reaches the database


async def queue_restyle(store: JobStore, source: dict[str, Any], *, limits: list[tuple[str, int]]) -> str:
    """Returns the new job id. Raises NotRestylable (v1 version), RestyleInvalid (no valid draw), RestyleLimitExceeded."""
    try:
        recent = await store.recent_styles(RECENT_STYLES)
    except Exception:  # memory only adds variety: never block a restyle on it
        log.exception("could not load recent styles; restyling without memory")
        recent = []
    last: RestyleInvalid | None = None
    for _ in range(ATTEMPTS):
        try:
            plan, tokens = restyle_version(source, load_v2(), load_library_v2(), salt=str(uuid.uuid4()), recent=recent)
            break
        except RestyleInvalid as e:
            log.warning("restyle draw rejected: %s", e)
            last = e
    else:
        assert last is not None
        raise last
    return await store.create_restyle(source, plan, tokens, limits=limits)
