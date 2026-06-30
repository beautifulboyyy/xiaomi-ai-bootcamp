from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="", alias="OPENAI_BASE_URL")
    model_name: str = Field(default="MiMo", alias="MODEL_NAME")
    database_path: str = Field(
        default=str(Path(__file__).resolve().parents[1] / "app.db"),
        alias="DATABASE_PATH",
    )
    ai_concurrency: int = Field(default=2, alias="AI_CONCURRENCY")
    ai_max_retries: int = Field(default=3, alias="AI_MAX_RETRIES")
    ai_validation_retries: int = Field(default=2, alias="AI_VALIDATION_RETRIES")


@lru_cache
def get_settings() -> Settings:
    return Settings()
