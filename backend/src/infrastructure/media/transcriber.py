from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from infrastructure.media.transcript_fetcher import TranscriptSegment


class MediaTranscriber(Protocol):
    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]: ...
