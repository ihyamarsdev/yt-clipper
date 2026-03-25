from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import FileResponse
from pydantic import HttpUrl, TypeAdapter
from starlette.responses import StreamingResponse

from application.services.clip_jobs import (
    ClipArtifactUnavailableError,
    ClipJobNotFoundError,
    ClipJobService,
    CreateClipJobCommand,
)
from application.validation.clip_range import InvalidClipRangeError
from application.validation.source_url import InvalidSourceUrlError
from domain.clip_job import ClipJob
from domain.user import User
from interfaces.http.dependencies import get_current_active_user
from interfaces.http.errors.validation_errors import build_validation_error
from interfaces.http.schemas.clip_jobs import ClipJobResponse, CreateClipJobRequest

router = APIRouter(prefix="/clip-jobs", tags=["clip-jobs"])
http_url_adapter = TypeAdapter(HttpUrl)


def get_clip_job_service(request: Request) -> ClipJobService:
    return request.app.state.clip_job_service


def to_clip_job_response(job: ClipJob, download_url: str | None = None) -> ClipJobResponse:
    return ClipJobResponse(
        jobId=job.job_id,
        status=job.status,
        sourceUrl=http_url_adapter.validate_python(job.source_url),
        sourceVideoId=job.source_video_id,
        sourceCacheStatus=job.source_cache_status,
        startTimeSeconds=job.start_time_seconds,
        endTimeSeconds=job.end_time_seconds,
        durationSeconds=job.duration_seconds,
        progressPercentage=job.progress_percentage,
        subtitleEnabled=job.subtitle_enabled,
        failureCode=job.failure_code,
        failureMessage=job.failure_message,
        retryable=job.retryable,
        downloadUrl=http_url_adapter.validate_python(download_url)
        if download_url is not None
        else None,
        expiresAt=job.expires_at,
        submittedAt=job.submitted_at,
        updatedAt=job.updated_at,
    )


@router.get("", response_model=list[ClipJobResponse])
async def list_clip_jobs(
    request: Request,
    current_user: User = Depends(get_current_active_user),
) -> list[ClipJobResponse]:
    service = get_clip_job_service(request)
    snapshots = await service.list_jobs()
    results = []
    for s in snapshots:
        download_url = None
        if s.download_url is not None:
            download_url = str(request.url_for("download_clip_job", job_id=s.job.job_id))
        results.append(to_clip_job_response(s.job, download_url))
    return results


@router.post("", response_model=ClipJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_clip_job(
    req: CreateClipJobRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
) -> ClipJobResponse:
    service = get_clip_job_service(request)
    try:
        job = await service.create_job(
            command=CreateClipJobCommand(
                source_url=str(req.source_url),
                source_video_id=req.source_video_id,
                start_time_seconds=req.start_time_seconds,
                end_time_seconds=req.end_time_seconds,
                subtitle_enabled=req.subtitle_enabled,
            )
        )
    except (InvalidSourceUrlError, InvalidClipRangeError) as exc:
        raise build_validation_error(exc) from exc

    return to_clip_job_response(job)


@router.get("/{job_id}/download")
async def download_clip_job(
    job_id: str,
    request: Request,
    current_user: User = Depends(get_current_active_user),
) -> Response:
    service = get_clip_job_service(request)
    object_store = request.app.state.object_store
    try:
        artifact = await service.get_download_artifact(job_id)
    except ClipJobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Clip job not found"
        ) from exc
    except ClipArtifactUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Clip job is not ready for download",
        ) from exc

    artifact_path = Path(artifact.storage_path)
    if artifact_path.exists():
        return FileResponse(
            path=artifact_path, media_type=artifact.content_type, filename=artifact.file_name
        )

    if object_store is not None and object_store.file_exists(artifact.storage_path):
        return StreamingResponse(
            object_store.iter_file_chunks(artifact.storage_path),
            media_type=artifact.content_type,
            headers={"Content-Disposition": f'attachment; filename="{artifact.file_name}"'},
        )

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip artifact not found")


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_clip_job(
    job_id: str,
    request: Request,
    current_user: User = Depends(get_current_active_user),
) -> None:
    service = get_clip_job_service(request)
    try:
        await service.delete_job(job_id)
    except ClipJobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Clip job not found"
        ) from exc
