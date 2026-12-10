from functools import lru_cache
from typing import Annotated, ClassVar, Literal, Self

from fastapi import Depends
from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_name: str = "python-api-template"
    app_version: str = "0.1.0"
    environment: Literal["development", "production"] = "development"
    debug: bool = False
    api_prefix: str = "/api/v1"
    log_level: str = "INFO"  # DEBUG | INFO | WARNING | ERROR | CRITICAL

    database_url: SecretStr | None = None

    # CORS
    cors_origins: list[str] = []

    @model_validator(mode="after")
    def validate_debug_mode(self) -> Self:
        """Reject production configurations that could expose tracebacks."""
        if self.environment == "production" and self.debug:
            raise ValueError("DEBUG cannot be enabled in production")
        return self

    # Interactive docs are exposed everywhere except production. Derived per-instance
    # from `environment` so the value tracks the resolved setting, not a class-body
    # snapshot taken once at import time.
    @property
    def docs_enabled(self) -> bool:
        return self.environment != "production"

    @property
    def docs_url(self) -> str | None:
        return "/docs" if self.docs_enabled else None

    @property
    def redoc_url(self) -> str | None:
        return "/redoc" if self.docs_enabled else None

    @property
    def openapi_url(self) -> str | None:
        return "/openapi.json" if self.docs_enabled else None

    def require_database_url(self) -> str:
        """Return the configured connection URL when starting database work."""
        url = self.database_url.get_secret_value().strip() if self.database_url is not None else ""
        if not url:
            raise ValueError("DATABASE_URL is required")
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]
