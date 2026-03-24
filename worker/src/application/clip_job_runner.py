from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from backend.src.application.services.clip_jobs import InMemoryClipJobService
from backend.src.application.validation.source_url import validate_source_url
from backend.src.domain.clip_job import ClipJob
from backend.src.domain.clip_job import ClipArtifact
from backend.src.domain.job_status import FailureCode, JobStatus
from backend.src.infrastructure.media.clipper import ClipRequest, MediaClipper
from backend.src.infrastructure.media.downloader import DownloadedMedia, MediaDownloader
from backend.src.infrastructure.storage.file_store import FileStore
from backend.src.infrastructure.storage.object_store import ObjectStore


def _source_object_key(video_id: str, storage_path: str) -> str:
    extension = Path(storage_path).suffix or ".mp4"
    return f"sources/{video_id}/source{extension}"


def _artifact_object_key(job_id: str, file_name: str) -> str:
    return f"clips/{job_id}/{file_name}"


async def process_clip_job(
    job: ClipJob,
    downloader: MediaDownloader,
    clipper: MediaClipper,
    file_store: FileStore,
    source_video_service: InMemoryClipJobService,
    object_store: ObjectStore | None = None,
) -> tuple[ClipJob, ClipArtifact | None]:
    started_at = datetime.now(UTC)
    job.status = JobStatus.VALIDATING
    job.updated_at = started_at

    storage_paths = file_store.create_job_paths(job.job_id, created_at=job.submitted_at)
    validated_source = validate_source_url(job.source_url)
    job.source_video_id = validated_source.video_id

    try:
        source_video_record = await source_video_service.get_source_video(
            validated_source.video_id
        )
        if source_video_record is not None:
            source_storage_path = source_video_record.storage_path
            if object_store is not None:
                local_source_path = (
                    storage_paths.temp_dir
                    / "cached-source"
                    / Path(source_storage_path).name
                )
                object_store.download_file(source_storage_path, local_source_path)
                source_storage_path = str(local_source_path)
            downloaded_media = DownloadedMedia(
                source_url=source_video_record.canonical_url,
                title=source_video_record.title,
                duration_seconds=source_video_record.duration_seconds,
                storage_path=source_storage_path,
            )
            job.source_cache_status = "hit"
            await source_video_service.touch_source_video(validated_source.video_id)
        else:
            job.status = JobStatus.DOWNLOADING
            downloaded_media = await downloader.download(
                job.source_url,
                str(file_store.source_video_dir(validated_source.video_id)),
            )
            source_path = Path(downloaded_media.storage_path)
            persisted_source_path = downloaded_media.storage_path
            if object_store is not None:
                persisted_source_path = object_store.upload_file(
                    source_path,
                    _source_object_key(
                        validated_source.video_id, downloaded_media.storage_path
                    ),
                    content_type="video/mp4",
                )
            source_video_record = file_store.create_source_video_record(
                video_id=validated_source.video_id,
                canonical_url=validated_source.canonical_url,
                title=downloaded_media.title,
                source_type=validated_source.source_type,
                duration_seconds=downloaded_media.duration_seconds,
                storage_path=persisted_source_path,
                file_size_bytes=source_path.stat().st_size,
                cached_at=datetime.now(UTC),
            )
            await source_video_service.save_source_video(source_video_record)
            job.source_cache_status = "miss"

        job.status = JobStatus.CLIPPING
        clipped_media = await clipper.clip(
            ClipRequest(
                media=downloaded_media,
                start_time_seconds=job.start_time_seconds,
                end_time_seconds=job.end_time_seconds,
                output_dir=str(storage_paths.output_dir),
                output_name=f"{job.job_id}.mp4",
            )
        )

        artifact_storage_path = clipped_media.storage_path
        if object_store is not None:
            artifact_storage_path = object_store.upload_file(
                Path(clipped_media.storage_path),
                _artifact_object_key(job.job_id, clipped_media.file_name),
                content_type="video/mp4",
            )

        artifact = file_store.create_artifact_record(
            job.job_id,
            clipped_media.file_name,
            clipped_media.file_size_bytes,
            storage_path=artifact_storage_path,
            created_at=datetime.now(UTC),
        )
        job.status = JobStatus.READY
        job.updated_at = artifact.created_at
        job.expires_at = artifact.download_expires_at

        return job, artifact
    except Exception as exc:
        job.status = JobStatus.FAILED
        job.failure_code = FailureCode.CLIPPING_FAILED
        job.failure_message = str(exc)
        job.retryable = True
        job.updated_at = datetime.now(UTC)
        return job, None
