from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./zonenews.db"
    claude_api_key: str = ""
    log_level: str = "INFO"
    fetch_interval_minutes: int = 15
    spacy_model: str = "en_core_web_sm"
    dedup_similarity_threshold: float = 0.80

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
