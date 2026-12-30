from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed runtime configuration loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="REPOPILOT_",
        extra="ignore",
    )

    profile: Literal["personal", "work"] = "personal"
    embedder: Literal["local", "gemini"] = "local"
    index_dir: Path = Field(default=Path(".repopilot"))
    gemini_api_key: str | None = None
    top_k: int = Field(default=5, ge=1, le=50)


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (call `.cache_clear()` in tests)."""
    return Settings()
