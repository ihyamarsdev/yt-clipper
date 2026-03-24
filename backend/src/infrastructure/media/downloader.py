from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(slots=True)
class DownloadedMedia:
    source_url: str
    title: str
    duration_seconds: int
    storage_path: str


class MediaDownloader(Protocol):
    async def download(self, source_url: str, destination_dir: str) -> DownloadedMedia: ...
