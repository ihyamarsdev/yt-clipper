from __future__ import annotations

import html as html_utils
import json
import os
import secrets
from pathlib import Path
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, ConfigDict, Field

from application.services.highlight_analyzer import (
    AUTH_URL,
    TOKEN_URL,
    WHAM_CLIENT_ID,
    ChatGPTOAuthManager,
    WhamHighlightAnalyzer,
    create_pkce_pair,
)

router = APIRouter(tags=["ai"])

OAUTH_SCOPE = "openid profile email offline_access"


class AiStatusResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    enabled: bool
    provider: str
    auth_mode: str = Field(alias="authMode")
    model: str
    oauth_supported: bool = Field(alias="oauthSupported")
    oauth_login_url: str = Field(alias="oauthLoginUrl")
    message: str


@router.get("/ai/status", response_model=AiStatusResponse)
async def get_ai_status(request: Request) -> AiStatusResponse:
    status_data = request.app.state.ai_status
    return AiStatusResponse(
        enabled=bool(status_data["enabled"]),
        provider=str(status_data["provider"]),
        authMode=str(status_data["auth_mode"]),
        model=str(status_data["model"]),
        oauthSupported=True,
        oauthLoginUrl="/ai/oauth/login",
        message=str(status_data["message"]),
    )


@router.get("/ai/oauth/login")
async def start_chatgpt_oauth(request: Request) -> RedirectResponse:
    redirect_uri = _get_redirect_uri(request)
    state = secrets.token_urlsafe(32)
    code_verifier, code_challenge = create_pkce_pair()
    request.app.state.chatgpt_oauth_pending = {
        "state": state,
        "code_verifier": code_verifier,
        "redirect_uri": redirect_uri,
    }

    query = urlencode(
        {
            "client_id": _get_oauth_client_id(),
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": OAUTH_SCOPE,
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
            "id_token_add_organizations": "true",
            "codex_cli_simplified_flow": "true",
            "originator": os.getenv("CHATGPT_OAUTH_ORIGINATOR", "opencode"),
        }
    )
    return RedirectResponse(
        url=f"{AUTH_URL}?{query}", status_code=status.HTTP_307_TEMPORARY_REDIRECT
    )


@router.get("/ai/oauth/callback", response_class=HTMLResponse)
@router.get("/auth/callback", response_class=HTMLResponse, include_in_schema=False)
async def complete_chatgpt_oauth(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
) -> HTMLResponse:
    pending = getattr(request.app.state, "chatgpt_oauth_pending", None)
    if not isinstance(pending, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No ChatGPT OAuth login attempt is currently in progress.",
        )
    try:
        if error:
            return _oauth_result_page("Authentication failed", error_description or error)
        if state != pending.get("state"):
            return _oauth_result_page("Authentication failed", "State validation failed.")
        if not code:
            return _oauth_result_page("Authentication failed", "Missing authorization code.")

        response = httpx.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": _get_oauth_client_id(),
                "code": code,
                "redirect_uri": str(pending.get("redirect_uri", "")),
                "code_verifier": str(pending.get("code_verifier", "")),
            },
            timeout=15.0,
        )
        if response.status_code < 200 or response.status_code >= 300:
            return _oauth_result_page(
                "Authentication failed",
                f"Token exchange failed with status {response.status_code}.",
            )

        tokens = response.json()
        if not isinstance(tokens, dict):
            return _oauth_result_page(
                "Authentication failed", "Token exchange returned invalid JSON."
            )

        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")
        if not isinstance(access_token, str) or not access_token:
            return _oauth_result_page("Authentication failed", "Missing access token.")
        if not isinstance(refresh_token, str) or not refresh_token:
            return _oauth_result_page("Authentication failed", "Missing refresh token.")

        auth_file = _get_auth_file_path()
        auth_file.parent.mkdir(parents=True, exist_ok=True)
        auth_manager = ChatGPTOAuthManager(auth_file=str(auth_file))
        auth_manager.store_tokens(tokens)

        model = os.getenv("CHATGPT_OAUTH_MODEL", "gpt-5.1-codex-mini")
        request.app.state.highlight_analyzer = WhamHighlightAnalyzer(
            auth_manager=auth_manager, model=model
        )
        request.app.state.ai_status = {
            "enabled": True,
            "provider": "openai",
            "auth_mode": "chatgpt_oauth",
            "model": model,
            "message": "AI uses server-side ChatGPT OAuth credentials.",
        }

        return _oauth_result_page(
            "Authentication successful",
            "ChatGPT OAuth is connected. Return to the app and refresh the page.",
        )
    except (httpx.HTTPError, OSError, RuntimeError, ValueError, json.JSONDecodeError):
        return _oauth_result_page(
            "Authentication failed",
            "Could not complete ChatGPT OAuth token exchange on the server.",
        )
    finally:
        request.app.state.chatgpt_oauth_pending = None


def _get_redirect_uri(request: Request) -> str:
    configured = os.getenv("CHATGPT_OAUTH_REDIRECT_URI", "").strip()
    if configured:
        if configured == "http://localhost:8000/ai/oauth/callback":
            return "http://localhost:1455/auth/callback"
        return configured
    return "http://localhost:1455/auth/callback"


def _get_auth_file_path() -> Path:
    configured = os.getenv("CHATGPT_OAUTH_AUTH_FILE", "").strip()
    if configured:
        return Path(configured)
    return Path("/app/data/chatgpt-oauth.json")


def _get_oauth_client_id() -> str:
    return os.getenv("CHATGPT_OAUTH_CLIENT_ID", WHAM_CLIENT_ID)


def _oauth_result_page(title: str, message: str) -> HTMLResponse:
    html_content = (
        "<html><body style='font-family:sans-serif;padding:24px'>"
        f"<h1>{html_utils.escape(title)}</h1>"
        f"<p>{html_utils.escape(message)}</p>"
        "<p>You can close this tab and return to YT Clipper.</p>"
        "</body></html>"
    )
    return HTMLResponse(content=html_content)
