from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    frontend_origin: str = "http://localhost:5173"
    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "afi_dalila"
    db_user: str = "root"
    db_password: str = ""
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_model: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

