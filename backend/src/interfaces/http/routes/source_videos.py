from __future__ import annotations

from typing import cast

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import HttpUrl, TypeAdapter

from application.services.clip_jobs import ClipJobNotFoundError, InMemoryClipJobService
from domain.user import User
from interfaces.http.dependencies import get_current_active_user
from interfaces.http.schemas.clip_jobs import SourceVideoResponse

router = APIRouter(prefix="/source-videos", tags=["source-videos"])
http_url_adapter = TypeAdapter(HttpUrl)


def get_clip_job_service(request: Request) -> InMemoryClipJobService:
    return request.app.state.clip_job_service


@router.get("", response_model=list[SourceVideoResponse])
async def list_source_videos(
    request: Request,
    current_user: User = Depends(get_current_active_user),
) -> list[SourceVideoResponse]:
    service = get_clip_job_service(request)
    items = await service.list_source_videos()
    return [
        SourceVideoResponse(
            videoId=item.video_id,
            canonicalUrl=cast(HttpUrl, http_url_adapter.validate_python(item.canonical_url)),
            title=item.title,
            sourceType=item.source_type,
            durationSeconds=item.duration_seconds,
            storagePath=item.storage_path,
            fileSizeBytes=item.file_size_bytes,
            cachedAt=item.cached_at,
            lastAccessedAt=item.last_accessed_at,
        )
        for item in items
    ]


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source_video(
    video_id: str,
    request: Request,
    current_user: User = Depends(get_current_active_user),
) -> None:
    service = get_clip_job_service(request)
    try:
        await service.delete_source_video(video_id)
    except ClipJobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Source video not found"
        ) from exc
