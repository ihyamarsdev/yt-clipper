from __future__ import annotations

from enum import StrEnum


class JobStatus(StrEnum):
    QUEUED = "queued"
    VALIDATING = "validating"
    DOWNLOADING = "downloading"
    CLIPPING = "clipping"
    READY = "ready"
    FAILED = "failed"
    EXPIRED = "expired"


class FailureCode(StrEnum):
    INVALID_URL = "invalid_url"
    UNSUPPORTED_SOURCE = "unsupported_source"
    INVALID_RANGE = "invalid_range"
    DURATION_EXCEEDED = "duration_exceeded"
    UNAVAILABLE_VIDEO = "unavailable_video"
    DOWNLOAD_FAILED = "download_failed"
    CLIPPING_FAILED = "clipping_failed"
    ARTIFACT_EXPIRED = "artifact_expired"
    CLEANUP_FAILED = "cleanup_failed"
    UNKNOWN_FAILURE = "unknown_failure"


class ProcessingStage(StrEnum):
    VALIDATION = "validation"
    METADATA_FETCH = "metadata_fetch"
    DOWNLOAD = "download"
    CLIPPING = "clipping"
    CLEANUP = "cleanup"


class AttemptOutcome(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    CLEANUP_COMPLETED = "cleanup_completed"
