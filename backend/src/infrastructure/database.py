from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlmodel import SQLModel

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/ytclipper",
)

SYNC_DATABASE_URL = DATABASE_URL.replace("+asyncpg", "").replace(
    "postgresql://", "postgresql://"
)

async_engine = create_async_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
sync_engine: Engine = create_engine(SYNC_DATABASE_URL, echo=False, pool_pre_ping=True)

# Async session for general application use
async_session_maker = async_sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)


class SyncSessionWithExec(Session):
    """Synchronous SQLAlchemy Session wrapper that provides exec() method.

    This is used for compatibility with fastapi-users-db-sqlmodel which calls
    exec() synchronously (without await). SQLAlchemy 2.0's AsyncSession.execute()
    is async, so we need a sync session for this library's synchronous API calls.
    """

    def exec(self, statement: Any) -> Any:
        """Execute a statement and return results synchronously.

        This mimics the SQLAlchemy session.exec() API for compatibility.
        """
        result = self.execute(statement)
        return result.scalars()


sync_session_maker = sessionmaker(
    sync_engine, class_=SyncSessionWithExec, expire_on_commit=False
)


async def init_db() -> None:
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session


def get_sync_session() -> SyncSessionWithExec:
    """Get a synchronous session for user management operations.

    fastapi-users-db-sqlmodel requires a session with exec() method
    that works synchronously. Use this for user database operations.
    """
    return sync_session_maker()


AsyncSessionDep = Annotated[AsyncSession, Depends(get_async_session)]
SyncSessionDep = Annotated[SyncSessionWithExec, Depends(get_sync_session)]
