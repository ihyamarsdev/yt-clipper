from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from application.services.highlight_analyzer import HighlightAnalyzer, WhamHighlightAnalyzer
from domain.user import User
from infrastructure.media.transcript_fetcher import (
    AudioTranscriptionError,
    TranscriptFetcher,
    TranscriptRateLimitError,
)
from interfaces.http.dependencies import get_current_active_user

router = APIRouter(prefix="/auto-clip", tags=["auto-clip"])
logger = logging.getLogger("yt_clipper.auto_clip")


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    source_url: HttpUrl = Field(alias="sourceUrl")
    clip_count: int = Field(default=3, alias="clipCount", ge=1, le=5)


class HighlightResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    title: str
    start_seconds: int = Field(alias="startSeconds")
    end_seconds: int = Field(alias="endSeconds")
    duration_seconds: int = Field(alias="durationSeconds")
    reason: str


class AnalyzeResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    video_title: str = Field(alias="videoTitle")
    video_duration: int = Field(alias="videoDuration")
    highlights: list[HighlightResponse]


def get_transcript_fetcher(request: Request) -> TranscriptFetcher:
    return request.app.state.transcript_fetcher


def get_highlight_analyzer(request: Request) -> HighlightAnalyzer | WhamHighlightAnalyzer | None:
    return request.app.state.highlight_analyzer


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_video(
    request: Request,
    req: AnalyzeRequest,
    current_user: User = Depends(get_current_active_user),
) -> AnalyzeResponse:
    fetcher = get_transcript_fetcher(request)
    analyzer = get_highlight_analyzer(request)
    if analyzer is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "AI is unavailable. Configure OPENAI_API_KEY or "
                "CHATGPT_OAUTH_AUTH_FILE on the server."
            ),
        )

    try:
        segments, metadata = await fetcher.fetch(str(req.source_url))
    except TranscriptRateLimitError as exc:
        logger.warning("Transcript retrieval rate-limited: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="YouTube temporarily rate limited transcript retrieval. Please try again later.",
        ) from exc
    except AudioTranscriptionError as exc:
        logger.warning("Audio transcription fallback failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Audio transcription fallback failed on the server.",
        ) from exc
    except Exception as exc:
        logger.warning("Transcript fetch failed for auto-clip: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not fetch transcript or transcription data from the source.",
        ) from exc

    if not segments:
        detail = (
            "No transcript/subtitles found for this video. The video may not have captions enabled."
        )
        if not fetcher.supports_audio_fallback():
            detail = (
                "No transcript/subtitles found for this video, and audio transcription fallback "
                "requires OPENAI_API_KEY on the server."
            )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
        )

    try:
        recommendations = await analyzer.analyze(segments, metadata, req.clip_count)
    except Exception as exc:
        logger.warning("AI analysis failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=(
                "AI analysis failed. Verify the server OpenAI API key or ChatGPT OAuth credentials."
            ),
        ) from exc

    return AnalyzeResponse(
        videoTitle=metadata.get("title", "Unknown"),
        videoDuration=int(metadata.get("duration_seconds", 0)),
        highlights=[
            HighlightResponse(
                title=r.title,
                startSeconds=r.start_seconds,
                endSeconds=r.end_seconds,
                durationSeconds=r.end_seconds - r.start_seconds,
                reason=r.reason,
            )
            for r in recommendations[: req.clip_count]
        ],
    )
