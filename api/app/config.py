from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    database_url: str
    api_key: str | None = None
    default_currency: str = "EUR"

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")


settings = Settings()