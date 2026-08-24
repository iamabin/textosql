from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    app_name: str = "textosql"
    bird_dev_root: Path = Path("/Users/chiwang/Mydesk/textosql/dev_20240627/dev_databases")# isnt that in .env?
    model_config = SettingsConfigDict(env_file = ".env", env_file_encoding = "utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()