import subprocess
import sys
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[3] / "scripts" / "check_structure.py"


def test_feature_lint(tmp_path: Path) -> None:
    app = tmp_path / "src" / "app"
    for name in ("todos", "users"):
        directory = app / name
        directory.mkdir(parents=True)
        for role in ("router", "service", "repository", "models", "schemas", "dependencies", "errors"):
            (directory / f"{role}.py").touch()
    (app / "health").mkdir()

    def run() -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, CHECKER], cwd=tmp_path, text=True, capture_output=True, check=False)  # noqa: S603

    assert run().returncode == 0
    (app / "todos" / "models.py").unlink()
    (app / "todos" / "queries.py").touch()
    _ = (app / "todos" / "router.py").write_text("from . import repository\nfrom ..users.service import User\n")
    _ = (app / "todos" / "repository.py").write_text("from app import users\nimport fastapi\n")
    result = run()
    assert result.returncode == 1
    assert "missing models.py" in result.stderr
    assert "queries.py: unrecognized feature file" in result.stderr
    assert "router.py:1: router cannot import repository" in result.stderr
    assert "router.py:2: todos cannot import feature users" in result.stderr
    assert "repository.py:1: todos cannot import feature users" in result.stderr
    assert "repository.py:2: place HTTP handling" in result.stderr
