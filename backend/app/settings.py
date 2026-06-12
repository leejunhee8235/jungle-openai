from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./jungle.db"
    secret_key: str = "change-me-in-development"
    access_token_expire_minutes: int = 60 * 24
    openai_api_key: str = ""
    openai_agent_model: str = "gpt-5.5"
    openai_embedding_model: str = "text-embedding-3-small"
    cors_origins: list[str] = ["http://localhost:5173"]
    admin_emails: list[str] = []

    @field_validator("cors_origins", "admin_emails", mode="before")
    @classmethod
    def split_csv_list(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
