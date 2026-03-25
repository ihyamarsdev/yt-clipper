from __future__ import annotations

import asyncio
from pathlib import Path

from .clipper import ClippedMedia, ClipRequest
from .subtitle_burner import SubtitleBurner


class FfmpegClipper:
    def __init__(self) -> None:
        self._subtitle_burner = SubtitleBurner()

    async def clip(self, request: ClipRequest) -> ClippedMedia:
        output_dir = Path(request.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / request.output_name
        duration_seconds = request.end_time_seconds - request.start_time_seconds

        process = await asyncio.create_subprocess_exec(
            "ffmpeg",
            "-y",
            "-ss",
            str(request.start_time_seconds),
            "-i",
            request.media.storage_path,
            "-t",
            str(duration_seconds),
            "-avoid_negative_ts",
            "make_zero",
            "-movflags",
            "+faststart",
            str(output_path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _, stderr = await process.communicate()

        if process.returncode != 0:
            raise RuntimeError(stderr.decode().strip() or "ffmpeg clipping failed")

        final_output_path = str(output_path)

        if request.subtitle_segments:
            sub_output_path = str(output_dir / f"with_subs_{request.output_name}")
            final_output_path = await self._subtitle_burner.burn_subtitles(
                str(output_path),
                request.subtitle_segments,
                sub_output_path,
            )
            output_path.unlink()

        final_path = Path(final_output_path)
        return ClippedMedia(
            storage_path=final_output_path,
            file_name=final_path.name,
            file_size_bytes=final_path.stat().st_size,
            duration_seconds=duration_seconds,
        )
