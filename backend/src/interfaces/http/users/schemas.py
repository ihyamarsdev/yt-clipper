from __future__ import annotations

from fastapi_users import schemas


class UserRead(schemas.BaseUser[str]):
    id: str
    email: str
    name: str | None = None
    is_active: bool = True
    is_superuser: bool = False
    is_verified: bool = False


class UserCreate(schemas.BaseUserCreate):
    email: str
    name: str | None = None
    password: str


class UserUpdate(schemas.BaseUserUpdate):
    email: str | None = None
    name: str | None = None
    password: str | None = None
