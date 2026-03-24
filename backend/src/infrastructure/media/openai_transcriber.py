from __future__ import annotations

from pathlib import Path
from typing import Any, cast

from openai import AsyncOpenAI

from infrastructure.media.transcriber import MediaTranscriber
from infrastructure.media.transcript_fetcher import TranscriptSegment


class OpenAiTranscriber(MediaTranscriber):
    def __init__(self, client: AsyncOpenAI, model: str = "whisper-1") -> None:
        self._client = client
        self._model = model

    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        with audio_path.open("rb") as audio_stream:
            response = await self._client.audio.transcriptions.create(
                file=audio_stream,
                model=self._model,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )

        segments = getattr(response, "segments", None)
        if not isinstance(segments, list):
            return []

        transcript_segments: list[TranscriptSegment] = []
        for segment in segments:
            segment_data = cast(Any, segment)
            start = getattr(segment_data, "start", None)
            end = getattr(segment_data, "end", None)
            text = getattr(segment_data, "text", None)
            if not isinstance(start, (int, float)):
                continue
            if not isinstance(end, (int, float)):
                continue
            if not isinstance(text, str) or not text.strip():
                continue
            transcript_segments.append(
                TranscriptSegment(
                    start_seconds=float(start),
                    end_seconds=float(end),
                    text=text.strip(),
                )
            )

        return transcript_segments
