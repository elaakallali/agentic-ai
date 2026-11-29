from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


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
    llm_base_url: str = "https://router.huggingface.co/v1/chat/completions"
    llm_timeout_seconds: float = 20.0
    llm_num_ctx: int = 1024
    llm_num_predict: int = 512
    llm_num_gpu: int = 0
    rag_corpus_path: str | None = None
    learning_journal_path: str | None = None
    whisper_model_path: str = "models/whisper-base"
    fuseki_base_url: str = "http://127.0.0.1:3030"
    fuseki_dataset: str = "dalila"
    fuseki_timeout_seconds: float = 10.0
    semantic_search_enabled: bool = True
    semantic_model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"
    semantic_top_k: int = 3
    semantic_threshold: float = 0.35

    model_config = SettingsConfigDict(env_file=ROOT_ENV_FILE, extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

