from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import logging
import os
import secrets
import time
from dataclasses import dataclass
from typing import Any

import httpx
from openai import AsyncOpenAI, OpenAI

from infrastructure.media.transcript_fetcher import TranscriptSegment

logger = logging.getLogger("yt_clipper.highlight_analyzer")

TOKEN_URL = "https://auth.openai.com/oauth/token"
AUTH_URL = "https://auth.openai.com/oauth/authorize"
WHAM_BASE_URL = "https://chatgpt.com/backend-api/wham"
WHAM_CLIENT_ID = "app_EMoamEEZ73f0CkXaXp7hrann"
WHAM_CLIENT_NAME = "yt-clipper"
WHAM_CLIENT_VERSION = "0.1.0"
WHAM_SAFETY_MARGIN_SECONDS = 30

SYSTEM_PROMPT = """\
You are an expert video editor. You will receive the transcript of a YouTube video \
(with timestamps) and video metadata. Your task is to identify 3–5 of the most \
interesting, engaging, or valuable segments that would make great short clips.

For each segment, provide:
- title: a catchy short title
- start_seconds: integer start time
- end_seconds: integer end time (clip must be ≤ 300 seconds)
- reason: why this segment is interesting

Return ONLY a valid JSON array of objects. No markdown, no extra text. Example:
[
  {
    "title": "Amazing moment",
    "start_seconds": 120,
    "end_seconds": 180,
    "reason": "The speaker reveals a surprising insight"
  }
]
"""


@dataclass(slots=True)
class HighlightRecommendation:
    title: str
    start_seconds: int
    end_seconds: int
    reason: str


@dataclass(slots=True)
class HighlightAnalyzer:
    client: AsyncOpenAI
    model: str = "gpt-4o-mini"

    async def analyze(
        self,
        segments: list[TranscriptSegment],
        metadata: dict[str, object],
        clip_count: int,
    ) -> list[HighlightRecommendation]:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_prompt(segments, metadata, clip_count)},
            ],
            temperature=0.4,
            max_tokens=1500,
        )

        raw = response.choices[0].message.content or "[]"
        return _parse_response(raw)


@dataclass(slots=True)
class ChatGPTOAuthManager:
    auth_file: str

    def _load(self) -> dict[str, object]:
        with open(self.auth_file, encoding="utf-8") as auth_stream:
            data = json.load(auth_stream)

        if not isinstance(data, dict):
            raise RuntimeError("ChatGPT OAuth auth file must contain a JSON object.")

        return data

    def _save(self, data: dict[str, object]) -> None:
        with open(self.auth_file, "w", encoding="utf-8") as auth_stream:
            json.dump(data, auth_stream, indent=2)

    def store_tokens(self, tokens: dict[str, Any]) -> dict[str, object]:
        existing_data = self._load_existing()
        data = _build_auth_data(
            tokens,
            fallback_account_id=_to_str(existing_data.get("accountId")),
            fallback_refresh_token=_to_str(existing_data.get("refresh")),
        )
        self._save(data)
        return data

    def has_configured_tokens(self) -> bool:
        data = self._load_existing()
        access_token = _to_str(data.get("access"))
        refresh_token = _to_str(data.get("refresh"))
        return bool(access_token or refresh_token)

    def ensure_valid(self) -> dict[str, object]:
        data = self._load()
        expires_at = _to_int(data.get("expires"))
        now_ms = int(time.time() * 1000)
        access_token = _to_str(data.get("access"))

        if access_token and expires_at >= now_ms + WHAM_SAFETY_MARGIN_SECONDS * 1000:
            return data

        refresh_token = _to_str(data.get("refresh"))
        if not refresh_token:
            raise RuntimeError("ChatGPT OAuth credentials are missing a refresh token.")

        response = httpx.post(
            TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "client_id": _get_wham_client_id(),
            },
            timeout=15.0,
        )
        if response.status_code < 200 or response.status_code >= 300:
            raise RuntimeError(
                f"ChatGPT OAuth token refresh failed with status {response.status_code}."
            )

        tokens = response.json()
        if not isinstance(tokens, dict):
            raise RuntimeError("ChatGPT OAuth token refresh returned an invalid payload.")

        updated = _build_auth_data(
            tokens,
            fallback_account_id=_to_str(data.get("accountId")),
            fallback_refresh_token=refresh_token,
        )
        self._save(updated)
        return updated

    def make_client(self) -> AsyncOpenAI:
        data = self.ensure_valid()
        access_token = _to_str(data.get("access"))
        if not access_token:
            raise RuntimeError("ChatGPT OAuth credentials are missing an access token.")

        headers = {"User-Agent": f"{WHAM_CLIENT_NAME}/{WHAM_CLIENT_VERSION}"}
        account_id = _to_str(data.get("accountId"))
        if account_id:
            headers["ChatGPT-Account-Id"] = account_id

        return AsyncOpenAI(
            api_key=access_token,
            base_url=WHAM_BASE_URL,
            default_headers=headers,
        )

    def make_sync_client(self) -> OpenAI:
        data = self.ensure_valid()
        access_token = _to_str(data.get("access"))
        if not access_token:
            raise RuntimeError("ChatGPT OAuth credentials are missing an access token.")

        headers = {"User-Agent": f"{WHAM_CLIENT_NAME}/{WHAM_CLIENT_VERSION}"}
        account_id = _to_str(data.get("accountId"))
        if account_id:
            headers["ChatGPT-Account-Id"] = account_id

        return OpenAI(
            api_key=access_token,
            base_url=WHAM_BASE_URL,
            default_headers=headers,
        )

    def _load_existing(self) -> dict[str, object]:
        try:
            return self._load()
        except (FileNotFoundError, json.JSONDecodeError, RuntimeError):
            return {}


@dataclass(slots=True)
class WhamHighlightAnalyzer:
    auth_manager: ChatGPTOAuthManager
    model: str = "gpt-5.1-codex-mini"

    async def analyze(
        self,
        segments: list[TranscriptSegment],
        metadata: dict[str, object],
        clip_count: int,
    ) -> list[HighlightRecommendation]:
        user_prompt = _build_user_prompt(segments, metadata, clip_count)
        raw = await asyncio.to_thread(self._analyze_sync, user_prompt)
        return _parse_response(raw)

    def _analyze_sync(self, user_prompt: str) -> str:
        client = self.auth_manager.make_sync_client()
        collected_text: list[str] = []

        with client.responses.create(
            model=self.model,
            instructions=SYSTEM_PROMPT,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": user_prompt,
                        }
                    ],
                }
            ],
            store=False,
            include=[],
            tools=[],
            tool_choice="auto",
            parallel_tool_calls=True,
            stream=True,
        ) as stream:
            for event in stream:
                event_type = getattr(event, "type", "")
                if event_type == "response.output_text.delta":
                    delta = getattr(event, "delta", None)
                    if isinstance(delta, str):
                        collected_text.append(delta)
                elif event_type == "response.output_text.done" and not collected_text:
                    text = getattr(event, "text", None)
                    if isinstance(text, str):
                        collected_text.append(text)

        return "".join(collected_text) or "[]"


def _build_user_prompt(
    segments: list[TranscriptSegment], metadata: dict[str, object], clip_count: int
) -> str:
    transcript_text = _format_transcript(segments)
    return (
        f"Video: {metadata.get('title', 'Unknown')}\n"
        f"Channel: {metadata.get('channel', 'Unknown')}\n"
        f"Duration: {metadata.get('duration_seconds', 0)} seconds\n"
        f"Requested clips: {clip_count}\n\n"
        f"Return exactly {clip_count} clips if the source supports it. "
        "If there are not enough strong moments, return fewer clips instead of inventing them.\n\n"
        f"Transcript:\n{transcript_text}"
    )


def _format_transcript(segments: list[TranscriptSegment]) -> str:
    lines: list[str] = []
    for seg in segments:
        start_m = int(seg.start_seconds) // 60
        start_s = int(seg.start_seconds) % 60
        lines.append(f"[{start_m}:{start_s:02d}] {seg.text}")
    return "\n".join(lines)


def _parse_response(raw: str) -> list[HighlightRecommendation]:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

    try:
        items = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("Failed to parse AI response: %s", raw[:200])
        return []

    if not isinstance(items, list):
        return []

    recommendations: list[HighlightRecommendation] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        try:
            rec = HighlightRecommendation(
                title=str(item.get("title", "Highlight")),
                start_seconds=int(item["start_seconds"]),
                end_seconds=int(item["end_seconds"]),
                reason=str(item.get("reason", "")),
            )
            if rec.end_seconds > rec.start_seconds and (rec.end_seconds - rec.start_seconds) <= 300:
                recommendations.append(rec)
        except (KeyError, ValueError, TypeError):
            continue

    return recommendations


def _build_auth_data(
    tokens: dict[str, Any],
    fallback_account_id: str | None = None,
    fallback_refresh_token: str | None = None,
) -> dict[str, object]:
    expires_in = _to_int(tokens.get("expires_in"))
    access_token = _to_str(tokens.get("access_token"))
    refresh_token = _to_str(tokens.get("refresh_token")) or (fallback_refresh_token or "")
    id_token = _to_str(tokens.get("id_token"))
    account_id = extract_account_id(id_token=id_token, access_token=access_token)
    data: dict[str, object] = {
        "type": "oauth",
        "access": access_token,
        "refresh": refresh_token,
        "expires": int(time.time() * 1000) + expires_in * 1000,
    }
    resolved_account_id = account_id or fallback_account_id
    if resolved_account_id:
        data["accountId"] = resolved_account_id
    return data


def extract_account_id(id_token: str | None, access_token: str | None) -> str | None:
    for token in [id_token, access_token]:
        if not token:
            continue
        try:
            payload_b64 = token.split(".")[1]
            payload_b64 += "=" * (-len(payload_b64) % 4)
            payload = json.loads(base64.urlsafe_b64decode(payload_b64))
        except (IndexError, ValueError, json.JSONDecodeError):
            continue

        if not isinstance(payload, dict):
            continue
        top_level_account_id = payload.get("chatgpt_account_id")
        if isinstance(top_level_account_id, str) and top_level_account_id:
            return top_level_account_id

        auth_namespace = payload.get("https://api.openai.com/auth")
        if isinstance(auth_namespace, dict):
            namespaced_account_id = auth_namespace.get("chatgpt_account_id")
            if isinstance(namespaced_account_id, str) and namespaced_account_id:
                return namespaced_account_id

        organizations = payload.get("organizations")
        if isinstance(organizations, list) and organizations:
            first_org = organizations[0]
            if isinstance(first_org, dict):
                org_id = first_org.get("id")
                if isinstance(org_id, str) and org_id:
                    return org_id
    return None


def _to_int(value: object) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str) and value.strip():
        return int(value)
    return 0


def _to_str(value: object) -> str:
    if isinstance(value, str):
        return value
    return ""


def create_pkce_pair() -> tuple[str, str]:
    code_verifier = secrets.token_urlsafe(96)
    digest = hashlib.sha256(code_verifier.encode("utf-8")).digest()
    code_challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("utf-8")
    return code_verifier, code_challenge


def _get_wham_client_id() -> str:
    return os.getenv("CHATGPT_OAUTH_CLIENT_ID", WHAM_CLIENT_ID)
