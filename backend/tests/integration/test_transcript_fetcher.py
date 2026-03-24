from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, cast

from infrastructure.media.audio_extractor import AudioExtractor
from infrastructure.media.downloader import DownloadedMedia
from infrastructure.media.transcript_fetcher import (
    TranscriptFetcher,
    TranscriptRateLimitError,
    TranscriptSegment,
    _extract_video_id,
    _pick_any_transcript,
)
from infrastructure.media.yt_dlp_downloader import YtDlpDownloader


class StubDownloader:
    def __init__(self) -> None:
        self.called = False

    async def download(self, source_url: str, destination_dir: str) -> DownloadedMedia:
        self.called = True
        media_path = Path(destination_dir) / "source.mp4"
        media_path.write_bytes(b"video")
        return DownloadedMedia(
            source_url=source_url,
            title="Video",
            duration_seconds=60,
            storage_path=str(media_path),
        )


class StubExtractor(AudioExtractor):
    def __init__(self) -> None:
        self.called = False

    async def extract(self, video_path: Path, output_path: Path) -> Path:
        self.called = True
        output_path.write_bytes(b"audio")
        return output_path


class StubTranscriber:
    def __init__(self, segments: list[TranscriptSegment]) -> None:
        self.called = False
        self._segments = segments

    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        self.called = True
        return self._segments


class StubTranscriptFetcher(TranscriptFetcher):
    def __init__(
        self,
        subtitle_fetcher: Callable[[str], tuple[list[TranscriptSegment], dict[str, Any]]],
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._subtitle_fetcher = subtitle_fetcher

    def _fetch_subtitles_sync(
        self, source_url: str
    ) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        return self._subtitle_fetcher(source_url)


class StubTranscript:
    def __init__(self, language_code: str, is_generated: bool) -> None:
        self.language_code = language_code
        self.is_generated = is_generated

    def fetch(self, preserve_formatting: bool = False):
        del preserve_formatting
        return []


async def test_fetch_prefers_subtitles_without_audio_fallback() -> None:
    downloader = StubDownloader()
    extractor = StubExtractor()
    transcriber = StubTranscriber(
        [TranscriptSegment(start_seconds=0, end_seconds=5, text="fallback")]
    )
    fetcher = StubTranscriptFetcher(
        subtitle_fetcher=lambda source_url: (expected_segments, metadata),
        fallback_downloader=downloader,
        fallback_audio_extractor=extractor,
        fallback_transcriber=transcriber,
    )
    expected_segments = [TranscriptSegment(start_seconds=1, end_seconds=3, text="caption")]
    metadata = {"title": "Video"}

    segments, actual_metadata = await fetcher.fetch("https://example.com")

    assert segments == expected_segments
    assert actual_metadata == metadata
    assert downloader.called is False
    assert extractor.called is False
    assert transcriber.called is False


async def test_fetch_uses_audio_transcription_fallback_when_captions_missing() -> None:
    downloader = StubDownloader()
    extractor = StubExtractor()
    expected_segments = [TranscriptSegment(start_seconds=0, end_seconds=5, text="fallback")]
    transcriber = StubTranscriber(expected_segments)
    metadata = {"title": "Video"}
    fetcher = StubTranscriptFetcher(
        subtitle_fetcher=lambda source_url: ([], metadata),
        fallback_downloader=downloader,
        fallback_audio_extractor=extractor,
        fallback_transcriber=transcriber,
    )

    segments, actual_metadata = await fetcher.fetch("https://example.com")

    assert segments == expected_segments
    assert actual_metadata["title"] == metadata["title"]
    assert actual_metadata["duration_seconds"] == 60
    assert downloader.called is True
    assert extractor.called is True
    assert transcriber.called is True


async def test_fetch_uses_audio_fallback_when_subtitle_fetch_raises() -> None:
    downloader = StubDownloader()
    extractor = StubExtractor()
    expected_segments = [TranscriptSegment(start_seconds=0, end_seconds=5, text="fallback")]
    transcriber = StubTranscriber(expected_segments)

    def raise_subtitle_error(source_url: str) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        del source_url
        raise RuntimeError("Subtitle endpoint timed out")

    fetcher = StubTranscriptFetcher(
        subtitle_fetcher=raise_subtitle_error,
        fallback_downloader=downloader,
        fallback_audio_extractor=extractor,
        fallback_transcriber=transcriber,
    )

    segments, actual_metadata = await fetcher.fetch("https://example.com")

    assert segments == expected_segments
    assert actual_metadata["title"] == "Video"
    assert downloader.called is True
    assert extractor.called is True
    assert transcriber.called is True


async def test_fetch_uses_audio_fallback_when_subtitle_fetch_is_rate_limited() -> None:
    downloader = StubDownloader()
    extractor = StubExtractor()
    expected_segments = [TranscriptSegment(start_seconds=0, end_seconds=5, text="fallback")]
    transcriber = StubTranscriber(expected_segments)

    def raise_subtitle_error(source_url: str) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        del source_url
        raise RuntimeError("HTTP Error 429: Too Many Requests")

    fetcher = StubTranscriptFetcher(
        subtitle_fetcher=raise_subtitle_error,
        fallback_downloader=downloader,
        fallback_audio_extractor=extractor,
        fallback_transcriber=transcriber,
    )

    segments, actual_metadata = await fetcher.fetch("https://example.com")

    assert segments == expected_segments
    assert actual_metadata["title"] == "Video"
    assert downloader.called is True
    assert extractor.called is True
    assert transcriber.called is True


async def test_fetch_returns_rate_limit_when_subtitle_fetch_is_rate_limited_and_no_fallback() -> (
    None
):
    def raise_subtitle_error(source_url: str) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        del source_url
        raise RuntimeError("HTTP Error 429: Too Many Requests")

    fetcher = StubTranscriptFetcher(subtitle_fetcher=raise_subtitle_error)

    try:
        await fetcher.fetch("https://example.com")
    except TranscriptRateLimitError:
        pass
    else:
        raise AssertionError("Expected TranscriptRateLimitError")


async def test_fetch_returns_empty_when_captions_missing_and_fallback_is_unavailable() -> None:
    metadata = {"title": "Video"}
    fetcher = StubTranscriptFetcher(subtitle_fetcher=lambda source_url: ([], metadata))

    segments, actual_metadata = await fetcher.fetch("https://example.com")

    assert segments == []
    assert actual_metadata == metadata


async def test_fetch_preserves_rate_limit_when_audio_fallback_is_also_rate_limited() -> None:
    downloader = StubDownloader()
    extractor = StubExtractor()

    class RateLimitedTranscriber:
        async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
            del audio_path
            raise RuntimeError("HTTP Error 429: Too Many Requests")

    def raise_subtitle_error(source_url: str) -> tuple[list[TranscriptSegment], dict[str, Any]]:
        del source_url
        raise RuntimeError("HTTP Error 429: Too Many Requests")

    fetcher = StubTranscriptFetcher(
        subtitle_fetcher=raise_subtitle_error,
        fallback_downloader=downloader,
        fallback_audio_extractor=extractor,
        fallback_transcriber=RateLimitedTranscriber(),
    )

    try:
        await fetcher.fetch("https://example.com")
    except TranscriptRateLimitError:
        pass
    else:
        raise AssertionError("Expected TranscriptRateLimitError")


def test_extract_video_id_supports_watch_urls() -> None:
    video_id = _extract_video_id("https://www.youtube.com/watch?v=abc123xyz09")

    assert video_id == "abc123xyz09"


def test_extract_video_id_supports_short_urls() -> None:
    video_id = _extract_video_id("https://youtu.be/abc123xyz09")

    assert video_id == "abc123xyz09"


def test_pick_any_transcript_prefers_manual_over_generated() -> None:
    transcript = _pick_any_transcript(
        [
            StubTranscript(language_code="en", is_generated=True),
            StubTranscript(language_code="id", is_generated=False),
        ]
    )

    assert transcript is not None
    assert transcript.language_code == "id"


def test_downloader_resolves_existing_non_mp4_output_path(tmp_path: Path) -> None:
    downloader = YtDlpDownloader()
    actual_file = tmp_path / "source.webm"
    actual_file.write_bytes(b"video")

    class FakeYoutubeDl:
        def prepare_filename(self, _info):
            return str(tmp_path / "source.mkv")

    resolved = downloader._resolve_output_path(cast(Any, FakeYoutubeDl()), {}, tmp_path)

    assert resolved == actual_file
