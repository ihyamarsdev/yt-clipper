from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from domain.clip_job import ClipArtifact
from domain.source_video import SourceVideoRecord


@dataclass(frozen=True, slots=True)
class StorageSettings:
    storage_root: Path
    output_root: Path
    retention_minutes: int = 30

    def __post_init__(self) -> None:
        if self.retention_minutes <= 0:
            raise ValueError("retention_minutes must be greater than zero")


@dataclass(frozen=True, slots=True)
class JobStoragePaths:
    job_id: str
    temp_dir: Path
    output_dir: Path
    expires_at: datetime


class FileStore:
    def __init__(self, settings: StorageSettings) -> None:
        self._settings = settings

    def ensure_roots(self) -> None:
        self._settings.storage_root.mkdir(parents=True, exist_ok=True)
        self._settings.output_root.mkdir(parents=True, exist_ok=True)
        self.job_records_root().mkdir(parents=True, exist_ok=True)
        self.source_cache_root().mkdir(parents=True, exist_ok=True)
        self.source_record_root().mkdir(parents=True, exist_ok=True)

    def create_job_paths(self, job_id: str, created_at: datetime | None = None) -> JobStoragePaths:
        now = created_at or datetime.now(UTC)
        temp_dir = self._settings.storage_root / "tmp" / job_id
        output_dir = self._settings.output_root / job_id
        temp_dir.mkdir(parents=True, exist_ok=True)
        output_dir.mkdir(parents=True, exist_ok=True)
        return JobStoragePaths(
            job_id=job_id,
            temp_dir=temp_dir,
            output_dir=output_dir,
            expires_at=now + timedelta(minutes=self._settings.retention_minutes),
        )

    def artifact_path(self, job_id: str, file_name: str) -> Path:
        return self._settings.output_root / job_id / file_name

    def job_records_root(self) -> Path:
        return self._settings.storage_root / "jobs"

    def job_record_path(self, job_id: str) -> Path:
        return self.job_records_root() / f"{job_id}.json"

    def source_cache_root(self) -> Path:
        return self._settings.storage_root / "sources"

    def source_record_root(self) -> Path:
        return self._settings.storage_root / "source-records"

    def source_video_dir(self, video_id: str) -> Path:
        return self.source_cache_root() / video_id

    def source_video_path(self, video_id: str, extension: str = ".mp4") -> Path:
        return self.source_video_dir(video_id) / f"source{extension}"

    def source_record_path(self, video_id: str) -> Path:
        return self.source_record_root() / f"{video_id}.json"

    def create_artifact_record(
        self,
        job_id: str,
        file_name: str,
        file_size_bytes: int,
        storage_path: str | None = None,
        created_at: datetime | None = None,
    ) -> ClipArtifact:
        now = created_at or datetime.now(UTC)
        return ClipArtifact(
            artifact_id=uuid4().hex,
            job_id=job_id,
            file_name=file_name,
            content_type="video/mp4",
            storage_path=storage_path or str(self.artifact_path(job_id, file_name)),
            file_size_bytes=file_size_bytes,
            created_at=now,
            download_expires_at=now + timedelta(minutes=self._settings.retention_minutes),
        )

    def resolve_download_url(self, job_id: str) -> str:
        return f"/clip-jobs/{job_id}/download"

    def create_source_video_record(
        self,
        video_id: str,
        canonical_url: str,
        title: str,
        source_type: str,
        duration_seconds: int,
        storage_path: str,
        file_size_bytes: int,
        cached_at: datetime | None = None,
    ) -> SourceVideoRecord:
        now = cached_at or datetime.now(UTC)
        return SourceVideoRecord(
            video_id=video_id,
            canonical_url=canonical_url,
            title=title,
            source_type=source_type,
            duration_seconds=duration_seconds,
            storage_path=storage_path,
            file_size_bytes=file_size_bytes,
            cached_at=now,
            last_accessed_at=now,
        )

    def is_expired(self, expires_at: datetime, now: datetime | None = None) -> bool:
        current = now or datetime.now(UTC)
        return current >= expires_at
