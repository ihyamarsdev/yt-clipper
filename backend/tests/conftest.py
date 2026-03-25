from __future__ import annotations

import os
import secrets
from typing import Any, Generator

import jwt
import pytest
from fastapi import FastAPI

os.environ.setdefault("JWT_SECRET", "test-secret-for-contract-tests-min32chars!!")
os.environ.setdefault(
    "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/ytclipper_test"
)


@pytest.fixture
def auth_headers() -> dict[str, str]:
    secret = os.environ["JWT_SECRET"]
    payload = {
        "sub": "test-user-id",
        "email": "test@example.com",
        "iat": 0,
        "exp": 9999999999,
    }
    token = jwt.encode(payload, secret, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def app_with_auth() -> Generator[FastAPI, None, None]:
    from interfaces.http.app import create_app
    from domain.user import User

    application = create_app()
    _apply_auth_override(application, User)
    yield application
    application.dependency_overrides.clear()


@pytest.fixture
def create_authenticated_app():
    from interfaces.http.app import create_app
    from domain.user import User

    def _create(service=None):
        application = create_app(service=service) if service else create_app()
        _apply_auth_override(application, User)
        return application

    return _create


def _apply_auth_override(application: FastAPI, User) -> None:
    test_user = User(
        id="test-user-id",
        email="test@example.com",
        name="Test User",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfXQfL2S4y",
        is_active=True,
        is_superuser=False,
        is_verified=True,
    )

    try:
        from interfaces.http.dependencies import get_current_user

        try:
            from interfaces.http.app import fastapi_users

            current_dep = fastapi_users.current_user(active=True)
            application.dependency_overrides[current_dep] = lambda: test_user
        except Exception:
            application.dependency_overrides[get_current_user] = lambda: test_user
    except Exception:
        pass
