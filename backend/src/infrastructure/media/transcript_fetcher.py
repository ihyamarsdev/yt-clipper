from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Iterable, Iterator, Protocol
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    CouldNotRetrieveTranscript,
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
)

from infrastructure.media.audio_extractor import AudioExtractor
from infrastructure.media.downloader import MediaDownloader
from infrastructure.media.transcriber import MediaTranscriber

logger = logging.getLogger("yt_clipper.transcript_fetcher")


@dataclass(slots=True)
class TranscriptSegment:
    start_seconds: float
    end_seconds: float
    text: str


class AudioTranscriptionError(RuntimeError):
    pass


class TranscriptRateLimitError(RuntimeError):
    pass


def _is_rate_limited_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return "429" in message or "too many requests" in message or "rate limit" in message


def _extract_video_id(source_url: str) -> str:
    parsed = urlparse(source_url)
    host = parsed.netloc.lower()

    if host in {"youtu.be", "www.youtu.be"}:
        video_id = parsed.path.strip("/")
        if video_id:
            return video_id

    if host.endswith("youtube.com"):
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            if video_id:
                return video_id

        path_parts = [part for part in parsed.path.split("/") if part]
        if len(path_parts) >= 2 and path_parts[0] in {"embed", "shorts", "live", "v"}:
            return path_parts[1]

    raise ValueError("Could not extract a YouTube video id from the source URL.")


class TranscriptSnippetLike(Protocol):
    text: str
    start: float
    duration: float


class TranscriptLike(Protocol):
    language_code: str
    is_generated: bool

    def fetch(self, preserve_formatting: bool = False) -> Iterable[TranscriptSnippetLike]: ...


class TranscriptListLike(Protocol):
    def find_transcript(self, language_codes: Iterable[str]) -> TranscriptLike: ...

    def __iter__(self) -> Iterator[TranscriptLike]: ...


class TranscriptApiClient(Protocol):
    def list(self, video_id: str) -> TranscriptListLike: ...


class YoutubeTranscriptApiClient:
    def __init__(self) -> None:
        self._api = YouTubeTranscriptApi()

    def list(self, video_id: str) -> TranscriptListLike:
        return self._api.list(video_id)


class TranscriptFetcher:
    def __init__(
        self,
        fallback_downloader: MediaDownloader | None = None,
        fallback_audio_extractor: AudioExtractor | None = None,
        fallback_transcriber: MediaTranscriber | None = None,
        transcript_client: TranscriptApiClient | None = None,
    ) -> None:
        self._fallback_downloader = fallback_downloader
        self._fallback_audio_extractor = fallback_audio_extractor
        self._fallback_transcriber = fallback_transcriber
        self._transcript_client = transcript_client or YoutubeTranscriptApiClient()

    async def fetch(self, source_url: str) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        subtitle_error: Exception | None = None
        metadata: dict[str, Any] = {}

        try:
            segments, metadata = await asyncio.to_thread(self._fetch_subtitles_sync, source_url)
        except Exception as exc:
            subtitle_error = exc
            segments = []
            logger.warning("Subtitle retrieval failed: %s", exc)

        if segments:
            return segments, metadata
        if not self.supports_audio_fallback():
            if subtitle_error is not None and _is_rate_limited_error(subtitle_error):
                raise TranscriptRateLimitError(str(subtitle_error)) from subtitle_error
            if subtitle_error is not None:
                raise subtitle_error
            return segments, metadata

        try:
            fallback_segments, fallback_metadata = await self._transcribe_from_audio(source_url)
        except Exception as exc:
            if (
                subtitle_error is not None
                and _is_rate_limited_error(subtitle_error)
                and _is_rate_limited_error(exc)
            ):
                raise TranscriptRateLimitError(str(exc)) from exc
            raise AudioTranscriptionError(str(exc)) from exc

        if fallback_segments:
            return fallback_segments, {**fallback_metadata, **metadata}
        if subtitle_error is not None and _is_rate_limited_error(subtitle_error):
            raise TranscriptRateLimitError(str(subtitle_error)) from subtitle_error
        if subtitle_error is not None:
            raise subtitle_error

        return fallback_segments, {**fallback_metadata, **metadata}

    def supports_audio_fallback(self) -> bool:
        return all(
            dependency is not None
            for dependency in [
                self._fallback_downloader,
                self._fallback_audio_extractor,
                self._fallback_transcriber,
            ]
        )

    def _fetch_subtitles_sync(
        self, source_url: str
    ) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        video_id = _extract_video_id(source_url)
        metadata = {
            "title": "Unknown",
            "duration_seconds": 0,
            "channel": "Unknown",
            "video_id": video_id,
        }

        transcript_list = self._transcript_client.list(video_id)

        try:
            transcript = transcript_list.find_transcript(["en", "id"])
        except NoTranscriptFound:
            transcript = _pick_any_transcript(transcript_list)
            if transcript is None:
                return [], metadata
        except (RequestBlocked, IpBlocked) as exc:
            raise TranscriptRateLimitError(str(exc)) from exc
        except CouldNotRetrieveTranscript:
            return [], metadata

        try:
            snippets = list(transcript.fetch(preserve_formatting=False))
        except (RequestBlocked, IpBlocked) as exc:
            raise TranscriptRateLimitError(str(exc)) from exc
        except CouldNotRetrieveTranscript:
            return [], metadata

        return [_snippet_to_segment(snippet) for snippet in snippets], metadata

    async def _transcribe_from_audio(
        self, source_url: str
    ) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        if not self.supports_audio_fallback():
            return [], {}

        fallback_downloader = self._fallback_downloader
        fallback_audio_extractor = self._fallback_audio_extractor
        fallback_transcriber = self._fallback_transcriber
        if (
            fallback_downloader is None
            or fallback_audio_extractor is None
            or fallback_transcriber is None
        ):
            return [], {}

        with TemporaryDirectory(prefix="yt-clipper-transcribe-") as temp_dir:
            temp_path = Path(temp_dir)
            downloaded_media = await fallback_downloader.download(source_url, str(temp_path))
            audio_path = await fallback_audio_extractor.extract(
                Path(downloaded_media.storage_path),
                temp_path / "transcription.mp3",
            )
            metadata = {
                "title": downloaded_media.title,
                "duration_seconds": downloaded_media.duration_seconds,
                "channel": "Unknown",
                "video_id": _safe_extract_video_id(source_url),
            }
            return await fallback_transcriber.transcribe(audio_path), metadata


def _pick_any_transcript(transcript_list: TranscriptListLike) -> TranscriptLike | None:
    manual_transcript: TranscriptLike | None = None
    generated_transcript: TranscriptLike | None = None

    for transcript in transcript_list:
        if not transcript.is_generated and manual_transcript is None:
            manual_transcript = transcript
        if transcript.is_generated and generated_transcript is None:
            generated_transcript = transcript

    return manual_transcript or generated_transcript


def _snippet_to_segment(snippet: TranscriptSnippetLike) -> TranscriptSegment:
    return TranscriptSegment(
        start_seconds=float(snippet.start),
        end_seconds=float(snippet.start + snippet.duration),
        text=str(snippet.text).strip(),
    )


def _safe_extract_video_id(source_url: str) -> str:
    try:
        return _extract_video_id(source_url)
    except ValueError:
        return ""
