from __future__ import annotations

from dataclasses import dataclass

from .clip_jobs import ClipJobService, ClipJobStatusSnapshot


@dataclass(slots=True)
class ClipJobStatusService:
    clip_job_service: ClipJobService

    async def get_status(self, job_id: str) -> ClipJobStatusSnapshot:
        return await self.clip_job_service.get_job(job_id)
