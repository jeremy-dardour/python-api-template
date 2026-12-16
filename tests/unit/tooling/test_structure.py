import subprocess
import sys
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[3] / "scripts" / "check_structure.py"


def test_structure_lint_reports_only_violations(tmp_path: Path) -> None:
    files = {
        "todos/queries.py": "",
        "todos/router.py": "from . import repository\nfrom app.core.database import SessionDep\n",
        "todos/service.py": "from sqlalchemy.orm import Session\nfrom sqlalchemy import select\n",
        "users/service.py": "from ..todos.service import TodoService\nfrom fastapi import HTTPException\n",
    }
    for name, source in files.items():
        path = tmp_path / "src" / "app" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_text(source)

    result = subprocess.run([sys.executable, CHECKER], cwd=tmp_path, text=True, capture_output=True, check=False)  # noqa: S603

    assert result.returncode == 1
    assert result.stderr.splitlines() == [
        "src/app/todos/queries.py: unrecognized feature file; propose a standard before adding a new role",
        "src/app/todos/router.py:1: router cannot import app.todos.repository",
        "src/app/todos/router.py:2: router cannot import app.core.database.SessionDep",
        "src/app/todos/service.py:2: service cannot import sqlalchemy.select",
        "src/app/users/service.py:1: users cannot import another feature: app.todos.service.TodoService",
        "src/app/users/service.py:2: service cannot import fastapi.HTTPException",
        "See docs/standards/structure.md.",
    ]
