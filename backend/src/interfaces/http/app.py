import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_users import FastAPIUsers
from openai import AsyncOpenAI

from application.services.clip_job_status import ClipJobStatusService
from application.services.clip_jobs import ClipJobService, InMemoryClipJobService
from application.services.dragonfly_queue import DragonflyQueueService
from application.services.highlight_analyzer import (
    ChatGPTOAuthManager,
    HighlightAnalyzer,
    WhamHighlightAnalyzer,
)
from domain.user import User
from infrastructure.database import init_db
from infrastructure.media.audio_extractor import AudioExtractor
from infrastructure.media.openai_transcriber import OpenAiTranscriber
from infrastructure.media.transcript_fetcher import TranscriptFetcher
from infrastructure.media.yt_dlp_downloader import YtDlpDownloader
from infrastructure.storage.file_store import FileStore, StorageSettings
from infrastructure.storage.object_store import load_object_store_from_env
from interfaces.http.auth.jwt import auth_backend
from interfaces.http.routes.ai_status import router as ai_status_router
from interfaces.http.routes.auto_clip import router as auto_clip_router
from interfaces.http.routes.clip_job_status import router as clip_job_status_router
from interfaces.http.routes.clip_jobs import router as clip_jobs_router
from interfaces.http.routes.source_videos import router as source_videos_router
from interfaces.http.users.manager import get_user_manager
from interfaces.http.users.schemas import UserCreate, UserRead, UserUpdate

# FastAPI Users instance — module level (before any route imports)
fastapi_users = FastAPIUsers[User, str](
    get_user_manager=get_user_manager,
    auth_backends=[auth_backend],
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    yield


def create_app(service: ClipJobService | None = None) -> FastAPI:
    app = FastAPI(
        title="YT Clipper API",
        description="API for YT Clipper including fastAPI users authentication",
        version="0.1.0",
        lifespan=lifespan,
    )

    allowed_origins = [
        origin.strip()
        for origin in os.getenv("CORS_ALLOW_ORIGINS", "http://localhost:3000").split(",")
        if origin.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    storage_root = os.getenv("CLIP_STORAGE_ROOT", "/app/data")
    output_root = os.getenv("CLIP_OUTPUT_ROOT", "/app/data/output")
    retention_minutes = int(os.getenv("CLIP_RETENTION_MINUTES", "30"))
    file_store = FileStore(
        StorageSettings(
            storage_root=Path(storage_root),
            output_root=Path(output_root),
            retention_minutes=retention_minutes,
        )
    )
    object_store = load_object_store_from_env()
    if object_store is not None:
        object_store.ensure_bucket()

    dragonfly_addr = os.getenv("DRAGONFLY_ADDR", "")
    use_redis_queue = bool(dragonfly_addr)

    if service is None:
        if use_redis_queue:
            service = DragonflyQueueService(
                file_store=file_store,
                redis_url=f"redis://{dragonfly_addr}",
                object_store=object_store,
            )
        else:
            service = InMemoryClipJobService(file_store=file_store, object_store=object_store)

    app.state.use_redis_queue = use_redis_queue
    app.state.clip_job_service = service
    app.state.clip_job_status_service = ClipJobStatusService(service)
    app.state.object_store = object_store

    openai_key = os.getenv("OPENAI_API_KEY", "")
    transcription_client = AsyncOpenAI(api_key=openai_key) if openai_key else None
    transcription_model = os.getenv("OPENAI_TRANSCRIPTION_MODEL", "whisper-1")

    app.state.transcript_fetcher = TranscriptFetcher(
        fallback_downloader=(
            YtDlpDownloader(format_selector="bestaudio/best", merge_output_format=None)
            if openai_key
            else None
        ),
        fallback_audio_extractor=AudioExtractor() if openai_key else None,
        fallback_transcriber=(
            OpenAiTranscriber(client=transcription_client, model=transcription_model)
            if transcription_client is not None
            else None
        ),
    )

    oauth_auth_file = os.getenv("CHATGPT_OAUTH_AUTH_FILE", "/app/data/chatgpt-oauth.json").strip()
    oauth_auth_path = Path(oauth_auth_file)

    oauth_manager = ChatGPTOAuthManager(auth_file=str(oauth_auth_path))

    if oauth_auth_path.exists() and oauth_manager.has_configured_tokens():
        model = os.getenv("CHATGPT_OAUTH_MODEL", "gpt-5.1-codex-mini")
        app.state.highlight_analyzer = WhamHighlightAnalyzer(
            auth_manager=oauth_manager,
            model=model,
        )
        app.state.ai_status = {
            "enabled": True,
            "provider": "openai",
            "auth_mode": "chatgpt_oauth",
            "model": model,
            "message": "AI uses server-side ChatGPT OAuth credentials.",
        }
    elif openai_key:
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if transcription_client is None:
            raise RuntimeError(
                "OPENAI_API_KEY is configured but the OpenAI client was not created."
            )
        app.state.highlight_analyzer = HighlightAnalyzer(
            client=transcription_client,
            model=model,
        )
        app.state.ai_status = {
            "enabled": True,
            "provider": "openai",
            "auth_mode": "openai_api_key",
            "model": model,
            "message": "AI uses a server-side OpenAI API key.",
        }
    else:
        app.state.highlight_analyzer = None
        app.state.ai_status = {
            "enabled": False,
            "provider": "openai",
            "auth_mode": "disabled",
            "model": "",
            "message": (
                "AI is unavailable. Configure OPENAI_API_KEY or connect "
                "ChatGPT OAuth from this app."
            ),
        }

    app.state.chatgpt_oauth_pending = None

    # FastAPI Users — authentication
    app.include_router(
        fastapi_users.get_auth_router(auth_backend),
        prefix="/auth/jwt",
        tags=["auth"],
    )
    app.include_router(
        fastapi_users.get_register_router(UserRead, UserCreate),
        prefix="/auth",
        tags=["auth"],
    )
    app.include_router(
        fastapi_users.get_users_router(UserRead, UserUpdate),
        prefix="/users",
        tags=["users"],
    )

    app.include_router(clip_jobs_router)
    app.include_router(clip_job_status_router)
    app.include_router(source_videos_router)
    app.include_router(ai_status_router)
    app.include_router(auto_clip_router)

    @app.get("/health", tags=["system"])
    async def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
