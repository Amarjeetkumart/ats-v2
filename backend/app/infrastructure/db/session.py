from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_async_database_url, get_settings

settings = get_settings()

engine = create_async_engine(
    get_async_database_url(settings.database_url),
    echo=settings.debug,
    future=True,
    connect_args={"ssl": True},  # ✅ THIS IS THE FIX
)


SessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
