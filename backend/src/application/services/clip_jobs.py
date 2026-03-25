from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Awaitable, Protocol
from uuid import uuid4

from domain.clip_job import ClipArtifact, ClipJob
from domain.job_status import FailureCode, JobStatus
from domain.source_video import SourceVideoRecord
from infrastructure.storage.file_store import FileStore
from infrastructure.storage.object_store import ObjectStore

from ..validation.clip_range import validate_clip_range
from ..validation.source_url import InvalidSourceUrlError, validate_source_url


@dataclass(slots=True)
class CreateClipJobCommand:
    source_url: str
    start_time_seconds: int
    end_time_seconds: int
    source_video_id: str | None = None
    subtitle_enabled: bool = False


@dataclass(slots=True)
class ClipJobStatusSnapshot:
    job: ClipJob
    artifact: ClipArtifact | None = None
    download_url: str | None = None


@dataclass(slots=True)
class SourceVideoListing:
    items: list[SourceVideoRecord]


class ClipJobService(Protocol):
    def create_job(self, command: CreateClipJobCommand) -> Awaitable[ClipJob]: ...

    def list_jobs(self) -> Awaitable[list[ClipJobStatusSnapshot]]: ...

    def get_job(self, job_id: str) -> Awaitable[ClipJobStatusSnapshot]: ...

    def get_download_artifact(self, job_id: str) -> Awaitable[ClipArtifact]: ...

    def expire_job(self, job_id: str, expired_at: datetime) -> Awaitable[ClipJob]: ...

    def delete_job(self, job_id: str) -> Awaitable[None]: ...


class ClipJobNotFoundError(KeyError):
    pass


class ClipArtifactUnavailableError(RuntimeError):
    pass


@dataclass(slots=True)
class InMemoryClipJobService:
    file_store: FileStore
    object_store: ObjectStore | None = None

    def __post_init__(self) -> None:
        self.file_store.ensure_roots()

    async def create_job(self, command: CreateClipJobCommand) -> ClipJob:
        validated_source = validate_source_url(command.source_url)
        if command.source_video_id and command.source_video_id != validated_source.video_id:
            raise InvalidSourceUrlError(
                "Selected cached video does not match the provided source URL"
            )
        validated_range = validate_clip_range(command.start_time_seconds, command.end_time_seconds)
        job_id = uuid4().hex
        now = datetime.now(UTC)
        paths = self.file_store.create_job_paths(job_id, created_at=now)
        source_video = await self.get_source_video(validated_source.video_id)

        job = ClipJob(
            job_id=job_id,
            source_url=validated_source.canonical_url,
            source_type=validated_source.source_type,
            start_time_seconds=validated_range.start_time_seconds,
            end_time_seconds=validated_range.end_time_seconds,
            duration_seconds=validated_range.duration_seconds,
            status=JobStatus.QUEUED,
            source_video_id=validated_source.video_id,
            source_cache_status="hit" if source_video is not None else "miss",
            subtitle_enabled=command.subtitle_enabled,
            submitted_at=now,
            updated_at=now,
            expires_at=paths.expires_at,
        )
        self._write_record(job, None)
        return job

    async def get_job(self, job_id: str) -> ClipJobStatusSnapshot:
        job, artifact = self._read_record(job_id)
        download_url = None
        if artifact is not None:
            download_url = self.file_store.resolve_download_url(job_id)

        return ClipJobStatusSnapshot(job=job, artifact=artifact, download_url=download_url)

    async def get_download_artifact(self, job_id: str) -> ClipArtifact:
        _, artifact = self._read_record(job_id)
        if artifact is None:
            raise ClipArtifactUnavailableError(job_id)
        return artifact

    async def expire_job(self, job_id: str, expired_at: datetime) -> ClipJob:
        job, artifact = self._read_record(job_id)
        job.status = JobStatus.EXPIRED
        job.updated_at = expired_at
        job.expires_at = expired_at
        self._write_record(job, artifact)
        return job

    async def delete_job(self, job_id: str) -> None:
        job, artifact = self._read_record(job_id)
        if self.object_store is not None and artifact is not None:
            self.object_store.delete_file(artifact.storage_path)
        else:
            artifact_path = Path(artifact.storage_path) if artifact else None
            if artifact_path and artifact_path.exists():
                artifact_path.unlink()
        record_path = self.file_store.job_record_path(job_id)
        if record_path.exists():
            record_path.unlink()

    async def claim_next_job(self) -> ClipJob | None:
        for record_path in sorted(self.file_store.job_records_root().glob("*.json")):
            job, artifact = self._read_record_path(record_path)
            if job.status is not JobStatus.QUEUED:
                continue

            job.status = JobStatus.VALIDATING
            job.updated_at = datetime.now(UTC)
            self._write_record(job, artifact)
            return job

        return None

    async def list_jobs(self) -> list[ClipJobStatusSnapshot]:
        snapshots: list[ClipJobStatusSnapshot] = []
        for record_path in sorted(self.file_store.job_records_root().glob("*.json")):
            try:
                job, artifact = self._read_record_path(record_path)
            except (KeyError, ValueError):
                continue
            download_url = None
            if artifact is not None:
                download_url = self.file_store.resolve_download_url(job.job_id)
            snapshots.append(
                ClipJobStatusSnapshot(job=job, artifact=artifact, download_url=download_url)
            )
        snapshots.sort(key=lambda s: s.job.submitted_at, reverse=True)
        return snapshots

    async def save_job(self, job: ClipJob, artifact: ClipArtifact | None = None) -> ClipJob:
        _, existing_artifact = self._read_record(job.job_id)
        self._write_record(job, artifact or existing_artifact)
        return job

    async def get_source_video(self, video_id: str) -> SourceVideoRecord | None:
        record_path = self.file_store.source_record_path(video_id)
        if not record_path.exists():
            return None
        payload = json.loads(record_path.read_text(encoding="utf-8"))
        return self._source_from_payload(payload)

    async def list_source_videos(self) -> list[SourceVideoRecord]:
        items: list[SourceVideoRecord] = []
        for record_path in sorted(self.file_store.source_record_root().glob("*.json")):
            payload = json.loads(record_path.read_text(encoding="utf-8"))
            items.append(self._source_from_payload(payload))
        return items

    async def save_source_video(self, source_video: SourceVideoRecord) -> SourceVideoRecord:
        self._write_source_record(source_video)
        return source_video

    async def touch_source_video(
        self, video_id: str, accessed_at: datetime | None = None
    ) -> SourceVideoRecord | None:
        source_video = await self.get_source_video(video_id)
        if source_video is None:
            return None
        source_video.last_accessed_at = accessed_at or datetime.now(UTC)
        self._write_source_record(source_video)
        return source_video

    async def delete_source_video(self, video_id: str) -> None:
        source_video = await self.get_source_video(video_id)
        if source_video is None:
            raise ClipJobNotFoundError(video_id)
        if self.object_store is not None:
            self.object_store.delete_file(source_video.storage_path)
        else:
            source_path = Path(source_video.storage_path)
            if source_path.exists():
                source_path.unlink()
        source_dir = self.file_store.source_video_dir(video_id)
        if source_dir.exists() and not any(source_dir.iterdir()):
            source_dir.rmdir()
        record_path = self.file_store.source_record_path(video_id)
        if record_path.exists():
            record_path.unlink()

    def _read_record(self, job_id: str) -> tuple[ClipJob, ClipArtifact | None]:
        return self._read_record_path(self.file_store.job_record_path(job_id))

    def _read_record_path(self, record_path: Path) -> tuple[ClipJob, ClipArtifact | None]:
        if not record_path.exists():
            raise ClipJobNotFoundError(record_path.stem)

        payload = json.loads(record_path.read_text(encoding="utf-8"))
        job_data = payload["job"]
        artifact_data = payload.get("artifact")

        job = ClipJob(
            job_id=job_data["job_id"],
            source_url=job_data["source_url"],
            source_type=job_data["source_type"],
            start_time_seconds=job_data["start_time_seconds"],
            end_time_seconds=job_data["end_time_seconds"],
            duration_seconds=job_data["duration_seconds"],
            status=JobStatus(job_data["status"]),
            source_video_id=job_data.get("source_video_id"),
            source_cache_status=job_data.get("source_cache_status"),
            failure_code=None
            if job_data["failure_code"] is None
            else FailureCode(job_data["failure_code"]),
            failure_message=job_data["failure_message"],
            retryable=job_data["retryable"],
            submitted_at=datetime.fromisoformat(job_data["submitted_at"]),
            updated_at=datetime.fromisoformat(job_data["updated_at"]),
            expires_at=None
            if job_data["expires_at"] is None
            else datetime.fromisoformat(job_data["expires_at"]),
        )

        artifact = None
        if artifact_data is not None:
            artifact = ClipArtifact(
                artifact_id=artifact_data["artifact_id"],
                job_id=artifact_data["job_id"],
                file_name=artifact_data["file_name"],
                content_type=artifact_data["content_type"],
                storage_path=artifact_data["storage_path"],
                file_size_bytes=artifact_data["file_size_bytes"],
                created_at=datetime.fromisoformat(artifact_data["created_at"]),
                download_expires_at=None
                if artifact_data["download_expires_at"] is None
                else datetime.fromisoformat(artifact_data["download_expires_at"]),
            )

        return job, artifact

    def _write_record(self, job: ClipJob, artifact: ClipArtifact | None) -> None:
        record_path = self.file_store.job_record_path(job.job_id)
        payload = {
            "job": {
                "job_id": job.job_id,
                "source_url": job.source_url,
                "source_type": job.source_type,
                "source_video_id": job.source_video_id,
                "source_cache_status": job.source_cache_status,
                "start_time_seconds": job.start_time_seconds,
                "end_time_seconds": job.end_time_seconds,
                "duration_seconds": job.duration_seconds,
                "status": job.status.value,
                "failure_code": None if job.failure_code is None else job.failure_code.value,
                "failure_message": job.failure_message,
                "retryable": job.retryable,
                "submitted_at": job.submitted_at.isoformat(),
                "updated_at": job.updated_at.isoformat(),
                "expires_at": None if job.expires_at is None else job.expires_at.isoformat(),
            },
            "artifact": None
            if artifact is None
            else {
                "artifact_id": artifact.artifact_id,
                "job_id": artifact.job_id,
                "file_name": artifact.file_name,
                "content_type": artifact.content_type,
                "storage_path": artifact.storage_path,
                "file_size_bytes": artifact.file_size_bytes,
                "created_at": artifact.created_at.isoformat(),
                "download_expires_at": None
                if artifact.download_expires_at is None
                else artifact.download_expires_at.isoformat(),
            },
        }
        record_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _source_from_payload(self, payload: dict[str, object]) -> SourceVideoRecord:
        return SourceVideoRecord(
            video_id=str(payload["video_id"]),
            canonical_url=str(payload["canonical_url"]),
            title=str(payload["title"]),
            source_type=str(payload["source_type"]),
            duration_seconds=int(str(payload["duration_seconds"])),
            storage_path=str(payload["storage_path"]),
            file_size_bytes=int(str(payload["file_size_bytes"])),
            cached_at=datetime.fromisoformat(str(payload["cached_at"])),
            last_accessed_at=datetime.fromisoformat(str(payload["last_accessed_at"])),
        )

    def _write_source_record(self, source_video: SourceVideoRecord) -> None:
        record_path = self.file_store.source_record_path(source_video.video_id)
        payload = {
            "video_id": source_video.video_id,
            "canonical_url": source_video.canonical_url,
            "title": source_video.title,
            "source_type": source_video.source_type,
            "duration_seconds": source_video.duration_seconds,
            "storage_path": source_video.storage_path,
            "file_size_bytes": source_video.file_size_bytes,
            "cached_at": source_video.cached_at.isoformat(),
            "last_accessed_at": source_video.last_accessed_at.isoformat(),
        }
        record_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
