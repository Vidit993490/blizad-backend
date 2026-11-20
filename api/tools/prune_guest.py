"""Delete guest projects older than N hours (default 24) and print their ids, one per line, so the renderer's
build folders can be removed to match:   python tools/prune_guest.py 24 | (cd ../renderer && node tools/prune_builds.mjs)
Run it from cron or a scheduled job on the deploy; scheduling is not set up yet."""
from __future__ import annotations

import asyncio
import sys

from app.core.config import get_settings
from app.core.db import create_pool
from app.jobs.store import JobStore


async def main(hours: int) -> None:
    pool = await create_pool(get_settings())
    try:
        for project_id in await JobStore(pool).prune_guest(hours):
            print(project_id)
    finally:
        await pool.close()


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 24))
