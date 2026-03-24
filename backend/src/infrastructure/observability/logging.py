from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime

from domain.job_status import FailureCode, JobStatus


@dataclass(slots=True)
class JobLogEvent:
    event: str
    job_id: str
    status: JobStatus | None = None
    failure_code: FailureCode | None = None
    message: str | None = None
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


def get_logger(name: str = "yt_clipper") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def log_job_event(logger: logging.Logger, event: JobLogEvent) -> None:
    logger.info(json.dumps(asdict(event), default=str))


def map_failure_to_message(failure_code: FailureCode) -> str:
    messages = {
        FailureCode.INVALID_URL: "The submitted URL is not a supported YouTube video.",
        FailureCode.UNSUPPORTED_SOURCE: "The submitted link is not a supported video source.",
        FailureCode.INVALID_RANGE: "The requested time range is invalid.",
        FailureCode.DURATION_EXCEEDED: "Requested clips must be 5 minutes or less.",
        FailureCode.UNAVAILABLE_VIDEO: "The source video is unavailable.",
        FailureCode.DOWNLOAD_FAILED: "The video could not be downloaded.",
        FailureCode.CLIPPING_FAILED: "The clip could not be generated.",
        FailureCode.ARTIFACT_EXPIRED: "This clip is no longer available for download.",
        FailureCode.CLEANUP_FAILED: "The clip was created, but cleanup could not finish.",
        FailureCode.UNKNOWN_FAILURE: "An unexpected error occurred while processing the clip.",
    }
    return messages[failure_code]
