from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    app_name: str = "textosql"
    bird_dev_root: Path = Path("/Users/chiwang/Mydesk/textosql/dev_20240627/dev_databases")# isnt that in .env?
    postgres_dsn: str = "postgresql+psycopg://postgres:postgres@localhost:5432/text2sql"

    openai_base_url: str = "http://127.0.0.1:1234/v1"
    openai_api_key: str = "lm-studio"
    chat_model: str = "qwen/qwen3.6-35b-a3b"
    openai_timeout_seconds: float = 180.0
    embedding_base_url: str = "http://127.0.0.1:1234/v1"
    embedding_api_key: str = "lm-studio"
    embedding_model: str = "text-embedding-bge-large-en-v1.5"
    embedding_dimensions: int = 1024

    # Python sandbox
    python_sandbox_mode: str = "docker"
    python_docker_image: str = "continuumio/anaconda3:latest"
    python_docker_memory_limit: str = "512m"
    python_timeout_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env.example",
        env_file_encoding="utf-8",
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()


