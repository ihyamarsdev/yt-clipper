from __future__ import annotations

import os

from fastapi_users.authentication import AuthenticationBackend, BearerTransport, JWTStrategy

SECRET = os.getenv("JWT_SECRET", "CHANGE_ME_IN_PRODUCTION")
LIFETIME_SECONDS = 3600


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=LIFETIME_SECONDS)


auth_backend = AuthenticationBackend(
    name="jwt",
    transport=BearerTransport(tokenUrl="auth/jwt/login"),
    get_strategy=get_jwt_strategy,
)
