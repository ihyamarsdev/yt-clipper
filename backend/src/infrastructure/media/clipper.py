from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from infrastructure.media.downloader import DownloadedMedia
from infrastructure.media.subtitle_burner import SubtitleSegment


@dataclass(slots=True)
class ClipRequest:
    media: DownloadedMedia
    start_time_seconds: int
    end_time_seconds: int
    output_dir: str
    output_name: str
    subtitle_segments: list[SubtitleSegment] | None = None


@dataclass(slots=True)
class ClippedMedia:
    storage_path: str
    file_name: str
    file_size_bytes: int
    duration_seconds: int


class MediaClipper(Protocol):
    async def clip(self, request: ClipRequest) -> ClippedMedia: ...
