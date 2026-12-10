from pathlib import Path

import pytest

from app.core.config import Settings


@pytest.mark.parametrize("configured", [None, "  "])
def test_database_url_is_required(configured: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    if configured is not None:
        monkeypatch.setenv("DATABASE_URL", configured)

    with pytest.raises(ValueError, match="DATABASE_URL is required"):
        _ = Settings().require_database_url()


def test_database_url_uses_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    url = "postgresql+psycopg://db/todos"
    monkeypatch.setenv("DATABASE_URL", url)

    assert Settings().require_database_url() == url
