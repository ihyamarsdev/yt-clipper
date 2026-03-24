from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any, cast

from yt_dlp import YoutubeDL

from .downloader import DownloadedMedia


def _get_js_runtimes() -> dict[str, dict[str, str]] | None:
    configured = os.getenv("YTDLP_JS_RUNTIME", "node").strip().lower()
    if not configured:
        return None
    return {configured: {}}


class YtDlpDownloader:
    def __init__(
        self,
        format_selector: str = "bv+ba/b",
        merge_output_format: str | None = "mp4",
    ) -> None:
        self._format_selector = format_selector
        self._merge_output_format = merge_output_format

    async def download(self, source_url: str, destination_dir: str) -> DownloadedMedia:
        return await asyncio.to_thread(self._download_sync, source_url, destination_dir)

    def _download_sync(self, source_url: str, destination_dir: str) -> DownloadedMedia:
        destination = Path(destination_dir)
        destination.mkdir(parents=True, exist_ok=True)
        output_template = destination / "source.%(ext)s"
        options: dict[str, Any] = {
            "format": self._format_selector,
            "noplaylist": True,
            "outtmpl": str(output_template),
            "quiet": True,
        }
        js_runtimes = _get_js_runtimes()
        if js_runtimes is not None:
            options["js_runtimes"] = js_runtimes
        if self._merge_output_format is not None:
            options["merge_output_format"] = self._merge_output_format

        with YoutubeDL(cast(Any, options)) as downloader:
            info = downloader.extract_info(source_url, download=True)
            prepared_path = self._resolve_output_path(downloader, cast(Any, info), destination)

        title = str(info.get("title") or "clip-source")
        duration_seconds = int(info.get("duration") or 0)

        return DownloadedMedia(
            source_url=source_url,
            title=title,
            duration_seconds=duration_seconds,
            storage_path=str(prepared_path),
        )

    def _resolve_output_path(self, downloader: YoutubeDL, info: Any, destination: Path) -> Path:
        prepared_path = Path(downloader.prepare_filename(cast(Any, info)))
        if prepared_path.exists():
            return prepared_path

        requested_downloads = info.get("requested_downloads")
        if isinstance(requested_downloads, list):
            for requested in requested_downloads:
                if not isinstance(requested, dict):
                    continue
                filepath = requested.get("filepath")
                if isinstance(filepath, str):
                    candidate = Path(filepath)
                    if candidate.exists():
                        return candidate

        matches = sorted(destination.glob("source.*"))
        if matches:
            return matches[0]

        return prepared_path
