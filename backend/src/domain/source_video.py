from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(slots=True)
class SourceVideoRecord:
    video_id: str
    canonical_url: str
    title: str
    source_type: str
    duration_seconds: int
    storage_path: str
    file_size_bytes: int
    cached_at: datetime = field(default_factory=utc_now)
    last_accessed_at: datetime = field(default_factory=utc_now)
