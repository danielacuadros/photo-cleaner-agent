"""Application settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    app_name: str = Field(default="Photo Cleaner Agent API")
    api_v1_prefix: str = Field(default="/api/v1")
    log_level: str = Field(default="INFO")
    phash_threshold_default: int = Field(default=0, ge=0, le=64)
    run_store_path: str = Field(default="data/runs")

    model_config = SettingsConfigDict(
        env_prefix="PHOTO_CLEANER_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def run_store_dir(self) -> Path:
        """Return absolute path for run storage."""
        return Path(self.run_store_path).resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a singleton settings instance."""
    return Settings()

