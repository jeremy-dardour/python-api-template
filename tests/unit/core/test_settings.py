from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_debug() -> None:
    with pytest.raises(ValidationError, match="DEBUG cannot be enabled in production"):
        _ = Settings(environment="production", debug=True)


def test_env_file_can_hold_ports_for_other_tools(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_HOST_PORT", raising=False)
    _ = (tmp_path / ".env").write_text(
        "POSTGRES_HOST_PORT=5442\nDATABASE_URL=postgresql+psycopg://127.0.0.1:${POSTGRES_HOST_PORT}/todos\n"
    )

    assert Settings().require_database_url() == "postgresql+psycopg://127.0.0.1:5442/todos"
