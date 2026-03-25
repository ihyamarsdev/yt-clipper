from __future__ import annotations

from fastapi.testclient import TestClient

from interfaces.http.app import create_app


def test_invalid_url_is_rejected_before_processing(auth_headers, app_with_auth) -> None:
    client = TestClient(app_with_auth)

    response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://example.com/video.mp4",
            "startTimeSeconds": 0,
            "endTimeSeconds": 10,
        },
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_invalid_time_range_is_rejected_before_processing(auth_headers) -> None:
    client = TestClient(create_app())

    response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "startTimeSeconds": 30,
            "endTimeSeconds": 20,
        },
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_oversized_clip_request_is_rejected_before_processing(auth_headers) -> None:
    client = TestClient(create_app())

    response = client.post(
        "/clip-jobs",
        json={
            "sourceUrl": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "startTimeSeconds": 0,
            "endTimeSeconds": 301,
        },
        headers=auth_headers,
    )

    assert response.status_code == 400
