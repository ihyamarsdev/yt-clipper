from __future__ import annotations

from fastapi.testclient import TestClient

from infrastructure.media.transcript_fetcher import (
    AudioTranscriptionError,
    TranscriptRateLimitError,
    TranscriptSegment,
)
from interfaces.http.app import create_app


def test_create_clip_job_rejects_invalid_payload(auth_headers, app_with_auth) -> None:
    client = TestClient(app_with_auth)

    response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=abc123",
            "startTimeSeconds": 0,
            "endTimeSeconds": 400,
        },
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_download_requires_existing_ready_job(auth_headers) -> None:
    client = TestClient(create_app())

    response = client.get("/clip-jobs/non-existent/download", headers=auth_headers)

    assert response.status_code in {404, 409}


def test_create_clip_job_accepts_matching_source_video_id(auth_headers) -> None:
    client = TestClient(create_app())

    response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "sourceVideoId": "dQw4w9WgXcQ",
            "startTimeSeconds": 0,
            "endTimeSeconds": 30,
        },
        headers=auth_headers,
    )

    assert response.status_code == 202
    payload = response.json()
    assert payload["sourceVideoId"] == "dQw4w9WgXcQ"


def test_create_clip_job_rejects_mismatched_source_video_id(auth_headers) -> None:
    client = TestClient(create_app())

    response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "sourceVideoId": "differentVideoId",
            "startTimeSeconds": 0,
            "endTimeSeconds": 30,
        },
        headers=auth_headers,
    )

    assert response.status_code == 400
    assert "does not match" in response.json()["detail"]["message"]


def test_auto_clip_requires_ai_configuration(monkeypatch, auth_headers) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)
    client = TestClient(create_app())

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123"},
        headers=auth_headers,
    )

    assert response.status_code == 503
    assert "CHATGPT_OAUTH_AUTH_FILE" in response.json()["detail"]


def test_auto_clip_mentions_openai_key_when_captions_are_missing(monkeypatch, auth_headers) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    class EmptyTranscriptFetcher:
        async def fetch(self, _source_url: str):
            return [], {"title": "Video", "duration_seconds": 1}

        def supports_audio_fallback(self) -> bool:
            return False

    class FakeAnalyzer:
        async def analyze(self, _segments, _metadata, _clip_count):
            return []

    app = create_app()
    app.state.transcript_fetcher = EmptyTranscriptFetcher()
    app.state.highlight_analyzer = FakeAnalyzer()
    client = TestClient(app)

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123"},
        headers=auth_headers,
    )

    assert response.status_code == 422
    assert "requires OPENAI_API_KEY" in response.json()["detail"]


def test_auto_clip_returns_502_when_audio_transcription_fallback_fails(
    monkeypatch, auth_headers
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    class FailingTranscriptFetcher:
        async def fetch(self, _source_url: str):
            raise AudioTranscriptionError("ffmpeg failed")

        def supports_audio_fallback(self) -> bool:
            return True

    class FakeAnalyzer:
        async def analyze(self, _segments, _metadata, _clip_count):
            return []

    app = create_app()
    app.state.transcript_fetcher = FailingTranscriptFetcher()
    app.state.highlight_analyzer = FakeAnalyzer()
    client = TestClient(app)

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123"},
        headers=auth_headers,
    )

    assert response.status_code == 502
    assert "Audio transcription fallback failed" in response.json()["detail"]


def test_auto_clip_returns_503_when_youtube_rate_limits_transcript_fetch(
    monkeypatch, auth_headers
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    class RateLimitedTranscriptFetcher:
        async def fetch(self, _source_url: str):
            raise TranscriptRateLimitError("HTTP Error 429: Too Many Requests")

        def supports_audio_fallback(self) -> bool:
            return True

    class FakeAnalyzer:
        async def analyze(self, _segments, _metadata, _clip_count):
            return []

    app = create_app()
    app.state.transcript_fetcher = RateLimitedTranscriptFetcher()
    app.state.highlight_analyzer = FakeAnalyzer()
    client = TestClient(app)

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123"},
        headers=auth_headers,
    )

    assert response.status_code == 503
    assert "temporarily rate limited" in response.json()["detail"]


def test_auto_clip_returns_200_when_fetcher_provides_post_fallback_segments(
    monkeypatch, auth_headers
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    class PostFallbackTranscriptFetcher:
        async def fetch(self, _source_url: str):
            return (
                [TranscriptSegment(start_seconds=5, end_seconds=20, text="important moment")],
                {"title": "Video", "duration_seconds": 120},
            )

        def supports_audio_fallback(self) -> bool:
            return True

    class HighlightStub:
        def __init__(self, title: str, start_seconds: int, end_seconds: int, reason: str) -> None:
            self.title = title
            self.start_seconds = start_seconds
            self.end_seconds = end_seconds
            self.reason = reason

    class FakeAnalyzer:
        async def analyze(self, _segments, _metadata, _clip_count):
            return [HighlightStub("Hook", 5, 20, "Strong opening")]

    app = create_app()
    app.state.transcript_fetcher = PostFallbackTranscriptFetcher()
    app.state.highlight_analyzer = FakeAnalyzer()
    client = TestClient(app)

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["videoTitle"] == "Video"
    assert payload["videoDuration"] == 120
    assert len(payload["highlights"]) == 1
    assert payload["highlights"][0]["title"] == "Hook"


def test_auto_clip_returns_503_when_subtitle_and_audio_paths_are_both_rate_limited(
    monkeypatch,
    auth_headers,
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    class RateLimitedTranscriptFetcher:
        async def fetch(self, _source_url: str):
            raise TranscriptRateLimitError("HTTP Error 429: Too Many Requests")

        def supports_audio_fallback(self) -> bool:
            return True

    class FakeAnalyzer:
        async def analyze(self, _segments, _metadata, _clip_count):
            return []

    app = create_app()
    app.state.transcript_fetcher = RateLimitedTranscriptFetcher()
    app.state.highlight_analyzer = FakeAnalyzer()
    client = TestClient(app)

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123"},
        headers=auth_headers,
    )

    assert response.status_code == 503
    assert "temporarily rate limited" in response.json()["detail"]


def test_auto_clip_passes_requested_clip_count(monkeypatch, auth_headers) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    class TranscriptFetcherStub:
        async def fetch(self, _source_url: str):
            return (
                [TranscriptSegment(start_seconds=0, end_seconds=10, text="hook")],
                {"title": "Video", "duration_seconds": 120},
            )

        def supports_audio_fallback(self) -> bool:
            return True

    class AnalyzerStub:
        def __init__(self) -> None:
            self.clip_count: int | None = None

        async def analyze(self, _segments, _metadata, clip_count):
            self.clip_count = clip_count
            return []

    analyzer = AnalyzerStub()
    app = create_app()
    app.state.transcript_fetcher = TranscriptFetcherStub()
    app.state.highlight_analyzer = analyzer
    client = TestClient(app)

    response = client.post(
        "/auto-clip/analyze",
        json={"sourceUrl": "https://www.youtube.com/watch?v=abc123", "clipCount": 5},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert analyzer.clip_count == 5
