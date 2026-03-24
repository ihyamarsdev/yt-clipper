from __future__ import annotations

from pathlib import Path

import pytest

from worker.src.application.clip_job_runner import process_clip_job
from backend.src.domain.clip_job import ClipJob
from backend.src.domain.job_status import JobStatus
from backend.src.infrastructure.media.clipper import (
    ClippedMedia,
    ClipRequest,
    MediaClipper,
)
from backend.src.infrastructure.media.downloader import DownloadedMedia, MediaDownloader
from backend.src.infrastructure.storage.file_store import FileStore, StorageSettings


class FakeDownloader(MediaDownloader):
    async def download(self, source_url: str, destination_dir: str) -> DownloadedMedia:
        return DownloadedMedia(
            source_url=source_url,
            title="Example",
            duration_seconds=120,
            storage_path=str(Path(destination_dir) / "source.mp4"),
        )


class FakeClipper(MediaClipper):
    async def clip(self, request: ClipRequest) -> ClippedMedia:
        return ClippedMedia(
            storage_path=str(Path(request.output_dir) / request.output_name),
            file_name=request.output_name,
            file_size_bytes=1024,
            duration_seconds=request.end_time_seconds - request.start_time_seconds,
        )


@pytest.mark.asyncio
async def test_worker_processes_clip_job_to_ready_state(tmp_path: Path) -> None:
    store = FileStore(
        StorageSettings(
            storage_root=tmp_path / "data",
            output_root=tmp_path / "data" / "output",
        )
    )
    store.ensure_roots()
    job = ClipJob(
        job_id="job-1",
        source_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        source_type="youtube_video",
        start_time_seconds=10,
        end_time_seconds=35,
        duration_seconds=25,
        status=JobStatus.QUEUED,
    )

    result, artifact = await process_clip_job(
        job, FakeDownloader(), FakeClipper(), store
    )

    assert result.status is JobStatus.READY
    assert artifact is not None
    assert artifact.job_id == job.job_id
