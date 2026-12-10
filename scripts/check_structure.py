"""Lint feature filenames and static imports using only the Python standard library."""

import ast
import sys
from importlib.util import resolve_name
from pathlib import Path

REQUIRED = {"router", "service", "repository", "models", "schemas", "dependencies"}
ALLOWED_FILES = {f"{role}.py" for role in REQUIRED | {"errors", "__init__"}}
EXEMPT = {"core", "health", "hello_world", "__pycache__"}

# Disallow shortcuts and reverse dependencies at the HTTP and persistence boundaries.
FORBIDDEN = {
    "router": {"repository", "models"},
    "service": {"router", "dependencies"},
    "repository": {"router", "service", "schemas", "dependencies"},
    "models": {"router", "service", "repository", "schemas", "dependencies"},
    "schemas": {"router", "service", "repository", "dependencies"},
}


def imports(node: ast.Import | ast.ImportFrom, package: str) -> list[str]:
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    module = resolve_name("." * node.level + (node.module or ""), package)
    return [f"{module}.{alias.name}" for alias in node.names]


def check(root: Path) -> list[str]:
    diagnostics: list[str] = []
    features = {p.name for p in root.iterdir() if p.is_dir() and p.name not in EXEMPT and not p.name.startswith(".")}
    for feature in sorted(features):
        directory = root / feature
        files = {path.relative_to(directory).as_posix() for path in directory.rglob("*.py")}
        for role in sorted(REQUIRED):
            if f"{role}.py" not in files:
                diagnostics.append(f"{directory}: missing {role}.py")
        for filename in sorted(files):
            path = directory / filename
            if filename not in ALLOWED_FILES:
                diagnostics.append(f"{path}: unrecognized feature file; propose a standard before adding a new role")
                continue
            for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
                if not isinstance(node, ast.Import | ast.ImportFrom):
                    continue
                for target in imports(node, f"app.{feature}"):
                    parts = target.split(".")
                    reason = ""
                    if parts[0] == "app" and len(parts) >= 2 and parts[1] in features - {feature}:
                        reason = f"{feature} cannot import feature {parts[1]}"
                    elif (
                        parts[:2] == ["app", feature]
                        and len(parts) >= 3
                        and parts[2] in FORBIDDEN.get(path.stem, set())
                    ):
                        reason = f"{path.stem} cannot import {parts[2]}"
                    elif path.stem == "router" and parts[0] == "sqlalchemy":
                        reason = "place database queries in repository.py"
                    elif path.stem in {"repository", "service", "models"} and parts[0] == "fastapi":
                        reason = "place HTTP handling in router.py and FastAPI wiring in dependencies.py"
                    if reason:
                        diagnostics.append(f"{path}:{node.lineno}: {reason}")
    return diagnostics


if __name__ == "__main__":
    problems = check(Path("src/app"))
    if problems:
        sys.exit("\n".join(problems))
