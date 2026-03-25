from __future__ import annotations

import asyncio
import logging
import re
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger("yt_clipper.subtitle_burner")


@dataclass
class SubtitleSegment:
    start_seconds: float
    end_seconds: float
    text: str


class SubtitleFormatter:
    @staticmethod
    def format_for_burner(segments: list[SubtitleSegment], output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            for segment in segments:
                start = SubtitleFormatter._format_timestamp(segment.start_seconds)
                end = SubtitleFormatter._format_timestamp(segment.end_seconds)
                text = SubtitleFormatter._escape_text(segment.text)
                f.write(f"{start} --> {end}\n")
                f.write(f"{text}\n\n")

        return output_path

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"

    @staticmethod
    def _escape_text(text: str) -> str:
        text = text.replace("\\", "\\\\")
        text = text.replace("\n", " ")
        text = re.sub(r"<[^>]+>", "", text)
        return text


class SubtitleBurner:
    async def burn_subtitles(
        self,
        video_path: str,
        subtitle_segments: list[SubtitleSegment],
        output_path: str,
    ) -> str:
        video_path_obj = Path(video_path)
        subtitle_path = video_path_obj.parent / "subtitles.srt"

        SubtitleFormatter.format_for_burner(subtitle_segments, subtitle_path)

        process = await asyncio.create_subprocess_exec(
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-vf",
            f"subtitles='{subtitle_path}'",
            "-c:a",
            "copy",
            output_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _, stderr = await process.communicate()

        try:
            subtitle_path.unlink()
        except OSError:
            pass

        if process.returncode != 0:
            raise RuntimeError(stderr.decode().strip() or "ffmpeg subtitle burning failed")

        return output_path
