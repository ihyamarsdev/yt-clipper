from __future__ import annotations

import asyncio
import logging
import os
from dataclasses import dataclass
from pathlib import Path

from backend.src.application.services.clip_jobs import InMemoryClipJobService
from worker.src.application.clip_job_runner import process_clip_job
from backend.src.infrastructure.media.ffmpeg_clipper import FfmpegClipper
from backend.src.infrastructure.media.yt_dlp_downloader import YtDlpDownloader
from backend.src.infrastructure.storage.file_store import FileStore, StorageSettings
from backend.src.infrastructure.storage.object_store import load_object_store_from_env


logger = logging.getLogger("yt_clipper.worker")


@dataclass(frozen=True, slots=True)
class WorkerSettings:
    storage_root: Path
    output_root: Path
    retention_minutes: int
    poll_interval_seconds: int


def load_settings() -> WorkerSettings:
    return WorkerSettings(
        storage_root=Path(os.getenv("CLIP_STORAGE_ROOT", "/app/data")),
        output_root=Path(os.getenv("CLIP_OUTPUT_ROOT", "/app/data/output")),
        retention_minutes=int(os.getenv("CLIP_RETENTION_MINUTES", "30")),
        poll_interval_seconds=int(os.getenv("WORKER_POLL_INTERVAL_SECONDS", "5")),
    )


async def poll_jobs() -> None:
    settings = load_settings()
    file_store = FileStore(
        StorageSettings(
            storage_root=settings.storage_root,
            output_root=settings.output_root,
            retention_minutes=settings.retention_minutes,
        )
    )
    file_store.ensure_roots()
    object_store = load_object_store_from_env()
    if object_store is not None:
        object_store.ensure_bucket()
    clip_job_service = InMemoryClipJobService(
        file_store=file_store, object_store=object_store
    )
    downloader = YtDlpDownloader()
    clipper = FfmpegClipper()

    logger.info(
        "Worker configured with storage_root=%s output_root=%s downloader=%s clipper=%s",
        settings.storage_root,
        settings.output_root,
        downloader.__class__.__name__,
        clipper.__class__.__name__,
    )

    while True:
        job = await clip_job_service.claim_next_job()
        if job is None:
            logger.debug("No queued clip jobs found")
            await asyncio.sleep(settings.poll_interval_seconds)
            continue

        logger.info("Claimed clip job %s", job.job_id)
        processed_job, artifact = await process_clip_job(
            job, downloader, clipper, file_store, clip_job_service, object_store
        )
        await clip_job_service.save_job(processed_job, artifact)

        logger.info(
            "Clip job %s finished with status %s",
            processed_job.job_id,
            processed_job.status.value,
        )
        await asyncio.sleep(settings.poll_interval_seconds)


async def main() -> None:
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
    logger.info("Starting clip worker")
    await poll_jobs()


if __name__ == "__main__":
    asyncio.run(main())
