from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )
    APP_NAME: str = "AnkyBox"

    ENVIRONMENT: Literal["development", "production", "testing"] = "development"
    DEBUG: bool = False
    LOG_LEVEL: Literal["INFO", "CRITICAL", "DEBUG", "WARNING", "ERROR"] = "INFO"

    API_BASE_URL: str = "http://localhost:8000/api"

    GOOGLE_CLIENT_ID: SecretStr
    GOOGLE_CLIENT_SECRET: SecretStr

    DATABASE_URL: SecretStr

    SESSION_SECRET_KEY: SecretStr
    SESSION_SAME_SITE: Literal["lax", "strict", "none"] = "lax"
    SESSION_COOKIE_NAME: str = "ankybox_session"
    SESSION_MAX_AGE: int = Field(default=604800, gt=0)

    @property
    def SESSION_COOKIE_SECURE(self) -> bool:
        return self.ENVIRONMENT == "production"


settings = Settings()
