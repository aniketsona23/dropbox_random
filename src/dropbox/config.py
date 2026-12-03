from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, ValidationInfo, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )
    APP_NAME: str = "AnkyBox"
    ROOT_DIR: Path = Path(__file__).parent.parent.parent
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

    STORAGE_ROOT: Path = ROOT_DIR / "storage"
    FILE_CHUNK_SIZE: int = Field(default=1024 * 1024, gt=0)
    MAX_FILE_SIZE: int = Field(default=100 * 1024 * 2024, gt=0)

    @property
    def SESSION_COOKIE_SECURE(self) -> bool:
        return self.ENVIRONMENT == "production"

    @field_validator("SESSION_SECRET_KEY")
    @classmethod
    def validate_session_secret(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 32:
            raise ValueError("Session secret must contain at least 32 characters")

        return value

    @field_validator("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "DATABASE_URL")
    @classmethod
    def validate_non_empty_secret(
        cls, value: SecretStr, info: ValidationInfo
    ) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError(f"Configuration value ({info.field_name}) cannot be empty")
        return value

    @model_validator(mode="after")
    def validate_production_settings(self) -> Self:
        if self.ENVIRONMENT == "production" and self.DEBUG:
            raise ValueError("Debug mode cannot be enabled in production")

        if self.SESSION_SAME_SITE != "lax":
            raise ValueError("SESSION_SAME_SITE cannot be strict or None")

        if self.ENVIRONMENT == "production":
            url = urlsplit(self.API_BASE_URL)
            if url.scheme != "https":
                raise ValueError("API URL should be in https in production.")

        return self

    @field_validator("API_BASE_URL")
    @classmethod
    def validate_api_url(cls, value: str) -> str:
        url = urlsplit(value)
        if not url.hostname:
            raise ValueError("Malformed API URL : No hostname found")

        if url.scheme not in ["http", "https"]:
            raise ValueError(
                "Malformed API URL : Invalid scheme  | Allowed : [http,https]"
            )

        if url.username is not None or url.password is not None:
            raise ValueError("API URL cannot contain credentials")

        if url.query or url.fragment:
            raise ValueError("API URL cannot contain queries or fragments")

        if url.path.rstrip("/") != "/api":
            raise ValueError("Malformed API URL : Path should end with /api")

        _ = url.port

        return value.rstrip("/")


settings = Settings()
