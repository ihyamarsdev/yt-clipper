from __future__ import annotations

import json

from fastapi.testclient import TestClient

from interfaces.http.app import create_app


def test_ai_status_reports_disabled_without_credentials(monkeypatch, app_with_auth) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    client = TestClient(app_with_auth)
    response = client.get("/ai/status")

    assert response.status_code == 200
    payload = response.json()
    assert payload["enabled"] is False
    assert payload["authMode"] == "disabled"
    assert payload["oauthSupported"] is True
    assert payload["oauthLoginUrl"] == "/ai/oauth/login"


def test_ai_status_reports_openai_api_key_mode(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    client = TestClient(create_app())
    response = client.get("/ai/status")

    assert response.status_code == 200
    payload = response.json()
    assert payload["enabled"] is True
    assert payload["authMode"] == "openai_api_key"
    assert payload["oauthSupported"] is True


def test_ai_status_reports_chatgpt_oauth_mode(monkeypatch, tmp_path) -> None:
    auth_file = tmp_path / "auth.json"
    auth_file.write_text(
        json.dumps(
            {
                "type": "oauth",
                "access": "test-access",
                "refresh": "test-refresh",
                "expires": 4102444800000,
                "accountId": "acct_123",
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("CHATGPT_OAUTH_AUTH_FILE", str(auth_file))

    client = TestClient(create_app())
    response = client.get("/ai/status")

    assert response.status_code == 200
    payload = response.json()
    assert payload["enabled"] is True
    assert payload["authMode"] == "chatgpt_oauth"
    assert payload["oauthSupported"] is True


def test_oauth_login_redirects_to_openai(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)
    monkeypatch.delenv("CHATGPT_OAUTH_REDIRECT_URI", raising=False)

    client = TestClient(create_app())
    response = client.get("/ai/oauth/login", follow_redirects=False)

    assert response.status_code == 307
    location = response.headers["location"]
    assert location.startswith("https://auth.openai.com/oauth/authorize?")
    assert "code_challenge_method=S256" in location
    assert "redirect_uri=http%3A%2F%2Flocalhost%3A1455%2Fauth%2Fcallback" in location


def test_oauth_login_rewrites_legacy_redirect_uri(monkeypatch) -> None:
    monkeypatch.setenv("CHATGPT_OAUTH_REDIRECT_URI", "http://localhost:8000/ai/oauth/callback")

    client = TestClient(create_app())
    response = client.get("/ai/oauth/login", follow_redirects=False)

    assert response.status_code == 307
    location = response.headers["location"]
    assert "redirect_uri=http%3A%2F%2Flocalhost%3A1455%2Fauth%2Fcallback" in location


def test_oauth_callback_requires_pending_login(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CHATGPT_OAUTH_AUTH_FILE", raising=False)

    client = TestClient(create_app())
    response = client.get("/ai/oauth/callback?code=test&state=test")

    assert response.status_code == 400
