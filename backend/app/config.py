
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    app_name: str = "Talent Market Scout"
    app_env: str = "development"
    debug: bool = True

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    frontend_url: str = "http://localhost:5173"

    # Groq
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"

    # Adzuna
    adzuna_app_id: str
    adzuna_app_key: str
    adzuna_country: str = "in"

    # PostgreSQL
    database_url: str
    checkpoint_database_url: str

    # Search configuration
    default_target_postings: int = 100
    min_postings_threshold: int = 30
    max_search_retries: int = 2
    analysis_batch_size: int = 50

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
