from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI First CRM HCP"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://ai_crm_user:ai_crm_password@localhost:5432/ai_crm_hcp"
    groq_api_key: str = ""
    groq_model: str = "gemma2-9b-it"
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()

