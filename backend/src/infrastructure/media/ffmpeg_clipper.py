from __future__ import annotations

import asyncio
from pathlib import Path

from .clipper import ClippedMedia, ClipRequest


class FfmpegClipper:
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

        return ClippedMedia(
            storage_path=str(output_path),
            file_name=request.output_name,
            file_size_bytes=output_path.stat().st_size,
            duration_seconds=duration_seconds,
        )
