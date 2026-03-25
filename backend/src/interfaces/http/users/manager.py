from __future__ import annotations

from typing import Any, Union

from fastapi import Depends, Request
from fastapi_users import BaseUserManager, schemas

from domain.user import User
from infrastructure.database import get_sync_session


class UserManager(BaseUserManager[User, str]):
    reset_password_token_secret = "RESET_PASSWORD_TOKEN_SECRET"
    verification_token_secret = "VERIFICATION_TOKEN_SECRET"

    def parse_id(self, value: Any) -> str:
        return str(value)

    async def validate_password(
        self, password: str, user: Union[schemas.BaseUserCreate, User]
    ) -> None:
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters")

    async def on_after_register(self, user: User, request: Request | None = None) -> None:
        print(f"User {user.id} ({user.email}) has registered.")

    async def on_after_forgot_password(
        self, user: User, token: str, request: Request | None = None
    ) -> None:
        print(f"User {user.email} forgot password. Token: {token}")

    async def on_after_request_verify(
        self, user: User, token: str, request: Request | None = None
    ) -> None:
        print(f"User {user.email} requested verification. Token: {token}")


async def get_user_db(
    session: Any = Depends(get_sync_session),
) -> Any:
    from fastapi_users_db_sqlmodel import SQLModelUserDatabase

    yield SQLModelUserDatabase(session, User)


async def get_user_manager(
    user_db: Any = Depends(get_user_db),
) -> UserManager:
    yield UserManager(user_db)
