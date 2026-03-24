from __future__ import annotations

from fastapi.testclient import TestClient

from interfaces.http.app import create_app


def test_clip_job_success_flow_returns_ready_job_and_download_url() -> None:
    client = TestClient(create_app())

    create_response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "startTimeSeconds": 10,
            "endTimeSeconds": 40,
        },
    )

    assert create_response.status_code == 202

    payload = create_response.json()
    job_id = payload["jobId"]

    status_response = client.get(f"/clip-jobs/{job_id}")

    assert status_response.status_code == 200
    assert status_response.json()["status"] in {
        "queued",
        "validating",
        "downloading",
        "clipping",
        "ready",
    }

    ready_response = client.get(f"/clip-jobs/{job_id}")

    assert ready_response.status_code == 200
    assert ready_response.json()["downloadUrl"].endswith(f"/clip-jobs/{job_id}/download")
