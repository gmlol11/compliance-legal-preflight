"""Application configuration loaded from environment variables."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings.

    Values are read from environment variables (and an optional ``.env`` file).
    Defaults mirror the docker-compose setup so the service runs without extra
    configuration in local development.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database / infra
    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/compliance_preflight"
    redis_url: str = "redis://redis:6379/0"

    # Local file storage
    upload_dir: str = "/app/storage/uploads"

    # Mock pipeline metadata
    pipeline_version: str = "mock-v1"

    # CORS — comma separated list of allowed frontend origins
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
