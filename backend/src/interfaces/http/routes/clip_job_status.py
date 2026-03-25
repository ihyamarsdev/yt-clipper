from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, status

from application.services.clip_job_status import ClipJobStatusService
from application.services.clip_jobs import ClipJobNotFoundError
from interfaces.http.routes.clip_jobs import to_clip_job_response

router = APIRouter(prefix="/clip-jobs", tags=["clip-jobs"])


def get_clip_job_status_service(request: Request) -> ClipJobStatusService:
    return request.app.state.clip_job_status_service


@router.get("/{job_id}")
async def get_clip_job_status(
    job_id: str,
    request: Request,
):
    service = get_clip_job_status_service(request)
    try:
        snapshot = await service.get_status(job_id)
    except ClipJobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Clip job not found"
        ) from exc

    download_url = None
    if snapshot.download_url is not None:
        download_url = str(request.url_for("download_clip_job", job_id=snapshot.job.job_id))

    return to_clip_job_response(snapshot.job, download_url)
