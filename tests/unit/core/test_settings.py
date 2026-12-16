from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_debug() -> None:
    with pytest.raises(ValidationError, match="DEBUG cannot be enabled in production"):
        _ = Settings(environment="production", debug=True)


@pytest.mark.parametrize("configured", [None, "  "])
def test_database_url_is_required(configured: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    if configured is not None:
        monkeypatch.setenv("DATABASE_URL", configured)

    with pytest.raises(ValueError, match="DATABASE_URL is required"):
        _ = Settings().require_database_url()


def test_startup_error_hides_the_database_password(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    # Pydantic truncates the input it prints, so only a short URL would reveal the password.
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:hunter2@h/d")
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("DEBUG", "true")

    with pytest.raises(ValidationError) as error:
        _ = Settings()

    assert "hunter2" not in str(error.value)


def test_env_file_can_hold_ports_for_other_tools(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_HOST_PORT", raising=False)
    _ = (tmp_path / ".env").write_text(
        "POSTGRES_HOST_PORT=5442\nDATABASE_URL=postgresql+psycopg://127.0.0.1:${POSTGRES_HOST_PORT}/app\n"
    )

    assert Settings().require_database_url() == "postgresql+psycopg://127.0.0.1:5442/app"
