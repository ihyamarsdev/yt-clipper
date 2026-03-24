from __future__ import annotations

import asyncio
import os

from worker.src.application.cleanup_expired_files import CleanupExpiredFilesService


async def run_cleanup_loop(cleanup_service: CleanupExpiredFilesService) -> None:
    interval_seconds = int(os.getenv("CLEANUP_SWEEP_INTERVAL_SECONDS", "300"))
    while True:
        await cleanup_service.run_once()
        await asyncio.sleep(interval_seconds)
