from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings


def test_production_rejects_debug() -> None:
    with pytest.raises(ValidationError, match="DEBUG cannot be enabled in production"):
        _ = Settings(environment="production", debug=True)


@pytest.mark.parametrize("configured", [None, "  "])
def test_production_requires_database_url(
    configured: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    if configured is not None:
        monkeypatch.setenv("DATABASE_URL", configured)
    with pytest.raises(ValidationError, match="DATABASE_URL is required in production"):
        _ = Settings(environment="production")


def test_production_accepts_configured_database_url() -> None:
    url = "postgresql+psycopg://db/todos"
    settings = Settings(environment="production", database_url=SecretStr(url))
    assert settings.database_url.get_secret_value() == url
