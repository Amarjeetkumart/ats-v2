from functools import lru_cache
from typing import List

from sqlalchemy.engine.url import URL, make_url
from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ATS Resume Score Checker"
    environment: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    secret_key: str
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    algorithm: str = "HS256"

    database_url: str

    redis_url: str | None = None
    
    cors_allowed_origins: List[AnyHttpUrl] = [
        AnyHttpUrl("http://localhost:5173"),
        AnyHttpUrl("http://localhost:3000"),
        AnyHttpUrl("http://localhost:5173/register"),
    ]

    public_base_url: AnyHttpUrl = AnyHttpUrl("http://localhost:8000")
    upload_dir: str = "storage/uploads"

    enable_docs: bool = True

    openai_api_key: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


def _render_url(url: URL, *, hide_password: bool = False) -> str:
    return url.render_as_string(hide_password=hide_password)


def get_async_database_url(raw_url: str) -> str:
    """Normalize the configured URL to use the asyncpg driver."""
    url = make_url(raw_url)
    if url.drivername == "postgresql+asyncpg":
        return raw_url
    return _render_url(url.set(drivername="postgresql+asyncpg"))


def get_sync_database_url(raw_url: str) -> str:
    """Normalize the configured URL to use the psycopg driver for Alembic."""
    url = make_url(raw_url)
    if url.drivername == "postgresql+psycopg":
        return raw_url
    return _render_url(url.set(drivername="postgresql+psycopg"))
