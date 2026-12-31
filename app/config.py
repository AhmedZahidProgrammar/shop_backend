from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "SHOP BACKEND API"
    database_url: str
    debug: bool = False

    # Tell Pydantic to load variables from the .env file
    # (path is anchored to the project root so it works from any working directory)
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")


# Cache the settings object so the .env file is only read once
@lru_cache
def get_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]
