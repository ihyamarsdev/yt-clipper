from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime

from domain.job_status import AttemptOutcome, FailureCode, JobStatus, ProcessingStage


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(slots=True)
class ClipJob:
    job_id: str
    source_url: str
    source_type: str
    start_time_seconds: int
    end_time_seconds: int
    duration_seconds: int
    status: JobStatus
    progress_percentage: int = 0
    source_video_id: str | None = None
    source_cache_status: str | None = None
    failure_code: FailureCode | None = None
    failure_message: str | None = None
    retryable: bool | None = None
    subtitle_enabled: bool = False
    submitted_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)
    expires_at: datetime | None = None

    def __post_init__(self) -> None:
        if self.start_time_seconds < 0:
            raise ValueError("start_time_seconds must be zero or greater")
        if self.end_time_seconds <= self.start_time_seconds:
            raise ValueError("end_time_seconds must be greater than start_time_seconds")
        if self.duration_seconds <= 0 or self.duration_seconds > 300:
            raise ValueError("duration_seconds must be between 1 and 300")
        if self.progress_percentage < 0 or self.progress_percentage > 100:
            raise ValueError("progress_percentage must be between 0 and 100")


@dataclass(slots=True)
class ClipArtifact:
    artifact_id: str
    job_id: str
    file_name: str
    content_type: str
    storage_path: str
    file_size_bytes: int
    created_at: datetime = field(default_factory=utc_now)
    download_expires_at: datetime | None = None

    def __post_init__(self) -> None:
        if self.content_type != "video/mp4":
            raise ValueError("content_type must be video/mp4")
        if self.file_size_bytes < 0:
            raise ValueError("file_size_bytes must be zero or greater")


@dataclass(slots=True)
class ProcessingAttempt:
    attempt_id: str
    job_id: str
    stage: ProcessingStage
    attempt_number: int
    started_at: datetime = field(default_factory=utc_now)
    ended_at: datetime | None = None
    outcome: AttemptOutcome | None = None
    error_details: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.attempt_number < 1:
            raise ValueError("attempt_number must be greater than zero")
