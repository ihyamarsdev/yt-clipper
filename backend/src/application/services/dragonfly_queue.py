from __future__ import annotations

import json
import logging
import os
from collections.abc import Awaitable as AwaitableABC
from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from domain.clip_job import ClipArtifact, ClipJob
from domain.job_status import FailureCode, JobStatus
from domain.source_video import SourceVideoRecord
from infrastructure.storage.file_store import FileStore
from infrastructure.storage.object_store import ObjectStore

from ..validation.clip_range import validate_clip_range
from ..validation.source_url import InvalidSourceUrlError, validate_source_url
from .clip_jobs import (
    ClipArtifactUnavailableError,
    ClipJobNotFoundError,
    ClipJobStatusSnapshot,
    CreateClipJobCommand,
)

if TYPE_CHECKING:
    pass

logger = logging.getLogger("yt_clipper.dragonfly_queue")


class DragonflyQueueService:
    def __init__(
        self,
        file_store: FileStore,
        redis_url: str | None = None,
        object_store: ObjectStore | None = None,
    ) -> None:
        from redis.asyncio import Redis, from_url

        self._redis_url = redis_url or os.getenv("DRAGONFLY_ADDR", "redis://localhost:6379")
        self._redis: Redis = from_url(self._redis_url, decode_responses=True)
        self._file_store = file_store
        self._object_store = object_store
        self._file_store.ensure_roots()

    async def close(self) -> None:
        await self._redis.close()

    async def create_job(self, command: CreateClipJobCommand) -> ClipJob:
        validated_source = validate_source_url(command.source_url)
        if command.source_video_id and command.source_video_id != validated_source.video_id:
            raise InvalidSourceUrlError(
                "Selected cached video does not match the provided source URL"
            )
        validated_range = validate_clip_range(command.start_time_seconds, command.end_time_seconds)

        job_id = uuid4().hex
        now = datetime.now(UTC)
        paths = self._file_store.create_job_paths(job_id, created_at=now)

        job = ClipJob(
            job_id=job_id,
            source_url=validated_source.canonical_url,
            source_type=validated_source.source_type,
            start_time_seconds=validated_range.start_time_seconds,
            end_time_seconds=validated_range.end_time_seconds,
            duration_seconds=validated_range.duration_seconds,
            status=JobStatus.QUEUED,
            progress_percentage=0,
            source_video_id=validated_source.video_id,
            source_cache_status="miss",
            subtitle_enabled=command.subtitle_enabled,
            submitted_at=now,
            updated_at=now,
            expires_at=paths.expires_at,
        )

        await self._save_job(job, None)

        job_json = json.dumps(
            {
                "jobId": job.job_id,
                "sourceUrl": job.source_url,
                "sourceType": job.source_type,
                "startTimeSeconds": job.start_time_seconds,
                "endTimeSeconds": job.end_time_seconds,
                "durationSeconds": job.duration_seconds,
                "status": job.status.value,
                "progressPercentage": job.progress_percentage,
                "sourceVideoId": job.source_video_id,
                "subtitleEnabled": job.subtitle_enabled,
                "submittedAt": job.submitted_at.isoformat(),
                "updatedAt": job.updated_at.isoformat(),
                "expiresAt": job.expires_at.isoformat() if job.expires_at else None,
            }
        )

        enqueue_result = self._redis.execute_command("LPUSH", "clip-jobs:queued", job_json)
        if isinstance(enqueue_result, AwaitableABC):
            await enqueue_result

        logger.info(f"Enqueued job {job.job_id}")
        return job

    async def get_job(self, job_id: str) -> ClipJobStatusSnapshot:
        job, artifact = await self._load_job(job_id)
        if job is None:
            raise ClipJobNotFoundError(job_id)

        download_url = None
        if artifact is not None:
            download_url = self._file_store.resolve_download_url(job_id)

        return ClipJobStatusSnapshot(job=job, artifact=artifact, download_url=download_url)

    async def get_download_artifact(self, job_id: str) -> ClipArtifact:
        _, artifact = await self._load_job(job_id)
        if artifact is None:
            raise ClipArtifactUnavailableError(job_id)
        return artifact

    async def list_jobs(self) -> list[ClipJobStatusSnapshot]:
        keys = await self._redis.keys("clip-job:*")
        snapshots = []

        for key in keys:
            job_id = key.replace("clip-job:", "")
            try:
                snapshot = await self.get_job(job_id)
                snapshots.append(snapshot)
            except ClipJobNotFoundError:
                continue

        snapshots.sort(key=lambda s: s.job.updated_at, reverse=True)
        return snapshots

    async def expire_job(self, job_id: str, expired_at: datetime) -> ClipJob:
        job, artifact = await self._load_job(job_id)
        if job is None:
            raise ClipJobNotFoundError(job_id)

        job.status = JobStatus.EXPIRED
        job.updated_at = expired_at
        job.expires_at = expired_at

        await self._save_job(job, artifact)
        return job

    async def delete_job(self, job_id: str) -> None:
        await self._redis.delete(f"clip-job:{job_id}")
        await self._redis.delete(f"clip-artifact:{job_id}")

    async def _save_job(self, job: ClipJob, artifact: ClipArtifact | None) -> None:
        job_key = f"clip-job:{job.job_id}"
        job_json = {
            "jobId": job.job_id,
            "sourceUrl": job.source_url,
            "sourceType": job.source_type,
            "startTimeSeconds": job.start_time_seconds,
            "endTimeSeconds": job.end_time_seconds,
            "durationSeconds": job.duration_seconds,
            "status": job.status.value,
            "progressPercentage": job.progress_percentage,
            "sourceVideoId": job.source_video_id,
            "sourceCacheStatus": job.source_cache_status,
            "failureCode": job.failure_code.value if job.failure_code else None,
            "failureMessage": job.failure_message,
            "retryable": job.retryable,
            "subtitleEnabled": job.subtitle_enabled,
            "submittedAt": job.submitted_at.isoformat(),
            "updatedAt": job.updated_at.isoformat(),
            "expiresAt": job.expires_at.isoformat() if job.expires_at else None,
        }
        await self._redis.set(job_key, json.dumps(job_json), ex=86400)

        if artifact:
            artifact_key = f"clip-artifact:{job.job_id}"
            artifact_json = {
                "artifactId": artifact.artifact_id,
                "jobId": artifact.job_id,
                "fileName": artifact.file_name,
                "contentType": artifact.content_type,
                "storagePath": artifact.storage_path,
                "fileSizeBytes": artifact.file_size_bytes,
                "createdAt": artifact.created_at.isoformat(),
                "downloadExpiresAt": artifact.download_expires_at.isoformat()
                if artifact.download_expires_at
                else None,
            }
            await self._redis.set(artifact_key, json.dumps(artifact_json), ex=86400)

    async def _load_job(self, job_id: str) -> tuple[ClipJob | None, ClipArtifact | None]:
        job_key = f"clip-job:{job_id}"
        job_json = await self._redis.get(job_key)

        if not job_json:
            return None, None

        data = json.loads(job_json)

        job = ClipJob(
            job_id=data["jobId"],
            source_url=data["sourceUrl"],
            source_type=data["sourceType"],
            start_time_seconds=data["startTimeSeconds"],
            end_time_seconds=data["endTimeSeconds"],
            duration_seconds=data["durationSeconds"],
            status=JobStatus(data["status"]),
            progress_percentage=data.get("progressPercentage", 0),
            source_video_id=data.get("sourceVideoId"),
            source_cache_status=data.get("sourceCacheStatus"),
            failure_code=FailureCode(data["failureCode"]) if data.get("failureCode") else None,
            failure_message=data.get("failureMessage"),
            retryable=data.get("retryable"),
            subtitle_enabled=data.get("subtitleEnabled", False),
            submitted_at=datetime.fromisoformat(data["submittedAt"]),
            updated_at=datetime.fromisoformat(data["updatedAt"]),
            expires_at=datetime.fromisoformat(data["expiresAt"]) if data.get("expiresAt") else None,
        )

        artifact = None
        artifact_key = f"clip-artifact:{job_id}"
        artifact_json = await self._redis.get(artifact_key)

        if artifact_json:
            a_data = json.loads(artifact_json)
            artifact = ClipArtifact(
                artifact_id=a_data["artifactId"],
                job_id=a_data["jobId"],
                file_name=a_data["fileName"],
                content_type=a_data["contentType"],
                storage_path=a_data["storagePath"],
                file_size_bytes=a_data["fileSizeBytes"],
                created_at=datetime.fromisoformat(a_data["createdAt"]),
                download_expires_at=datetime.fromisoformat(a_data["downloadExpiresAt"])
                if a_data.get("downloadExpiresAt")
                else None,
            )

        return job, artifact

    async def get_source_video(self, video_id: str) -> SourceVideoRecord | None:
        key = f"source-video:{video_id}"
        data = await self._redis.get(key)
        if not data:
            return None

        sd = json.loads(data)
        return SourceVideoRecord(
            video_id=sd["videoId"],
            canonical_url=sd["canonicalUrl"],
            title=sd["title"],
            source_type=sd["sourceType"],
            duration_seconds=sd["durationSeconds"],
            storage_path=sd["storagePath"],
            file_size_bytes=sd["fileSizeBytes"],
            cached_at=datetime.fromisoformat(sd["cachedAt"]),
            last_accessed_at=datetime.fromisoformat(sd["lastAccessedAt"]),
        )

    async def save_source_video(self, record: SourceVideoRecord) -> None:
        key = f"source-video:{record.video_id}"
        data = {
            "videoId": record.video_id,
            "canonicalUrl": record.canonical_url,
            "title": record.title,
            "sourceType": record.source_type,
            "durationSeconds": record.duration_seconds,
            "storagePath": record.storage_path,
            "fileSizeBytes": record.file_size_bytes,
            "cachedAt": record.cached_at.isoformat(),
            "lastAccessedAt": record.last_accessed_at.isoformat(),
        }
        await self._redis.set(key, json.dumps(data), ex=86400 * 30)

    async def touch_source_video(self, video_id: str) -> None:
        key = f"source-video:{video_id}"
        data = await self._redis.get(key)
        if data:
            sd = json.loads(data)
            sd["lastAccessedAt"] = datetime.now(UTC).isoformat()
            await self._redis.set(key, json.dumps(sd), ex=86400 * 30)
