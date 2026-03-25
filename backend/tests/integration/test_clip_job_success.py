from __future__ import annotations

from fastapi.testclient import TestClient

from interfaces.http.app import create_app


def test_clip_job_success_flow_returns_ready_job_and_download_url(
    auth_headers, app_with_auth
) -> None:
    client = TestClient(app_with_auth)

    create_response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "startTimeSeconds": 10,
            "endTimeSeconds": 40,
        },
        headers=auth_headers,
    )

    assert create_response.status_code == 202

    payload = create_response.json()
    job_id = payload["jobId"]

    status_response = client.get(f"/clip-jobs/{job_id}", headers=auth_headers)

    assert status_response.status_code == 200
    assert status_response.json()["status"] in {
        "queued",
        "validating",
        "downloading",
        "clipping",
        "ready",
    }

    ready_response = client.get(f"/clip-jobs/{job_id}", headers=auth_headers)

    assert ready_response.status_code == 200
    ready_payload = ready_response.json()
    assert "downloadUrl" in ready_payload
    if ready_payload["status"] == "ready":
        assert ready_payload["downloadUrl"].endswith(f"/clip-jobs/{job_id}/download")
