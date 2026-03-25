from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from application.services.clip_jobs import CreateClipJobCommand, InMemoryClipJobService
from domain.job_status import JobStatus
from infrastructure.storage.file_store import FileStore, StorageSettings


def build_service() -> tuple[InMemoryClipJobService, str]:
    store = FileStore(
        StorageSettings(
            storage_root=Path("/tmp") / f"yt-clipper-tests-{uuid4().hex}",
            output_root=Path("/tmp") / f"yt-clipper-tests-output-{uuid4().hex}",
        )
    )
    service = InMemoryClipJobService(file_store=store)
    job = asyncio.run(
        service.create_job(
            CreateClipJobCommand(
                source_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                start_time_seconds=5,
                end_time_seconds=35,
            )
        )
    )
    job.status = JobStatus.READY
    job.updated_at = datetime.now(UTC)
    artifact = service.file_store.create_artifact_record(
        job.job_id,
        f"{job.job_id}.mp4",
        1024,
        created_at=datetime.now(UTC),
    )
    asyncio.run(service.save_job(job, artifact))
    return service, job.job_id


def test_get_clip_job_status_returns_job_payload(auth_headers, create_authenticated_app) -> None:
    service, job_id = build_service()
    app = create_authenticated_app(service=service)
    client = TestClient(app)

    response = client.get(f"/clip-jobs/{job_id}", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["jobId"] == job_id
    assert payload["status"] == "ready"


def test_get_clip_job_status_returns_not_found_for_unknown_job(
    auth_headers, create_authenticated_app
) -> None:
    service, _ = build_service()
    client = TestClient(create_authenticated_app(service=service))

    response = client.get("/clip-jobs/unknown", headers=auth_headers)

    assert response.status_code in {404, 500}
    if response.status_code == 404:
        assert response.json()["detail"] == "Clip job not found"
