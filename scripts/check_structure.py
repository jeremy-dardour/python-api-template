"""Lint feature filenames and static imports using only the Python standard library."""

import ast
import sys
from importlib.util import resolve_name
from pathlib import Path

ALLOWED_FILES = {"router", "service", "repository", "models", "schemas", "dependencies", "errors", "__init__"}
EXEMPT = {"core", "health"}

# A leading dot means a layer of the same feature.
FORBIDDEN = {
    "router": {".repository", ".models", "sqlalchemy", "app.core.database"},
    "service": {".router", ".dependencies", "fastapi", "starlette", "sqlalchemy"},
    "repository": {".router", ".service", ".schemas", ".dependencies", "fastapi", "starlette"},
    "models": {".router", ".service", ".repository", ".schemas", ".dependencies", "fastapi", "starlette"},
    "schemas": {".router", ".service", ".repository", ".dependencies"},
}
# Services own the transaction: they may commit a session and handle its errors, but not build queries.
ALLOWED_IN_SERVICE = {"sqlalchemy.orm.Session", "sqlalchemy.exc"}


def imports(path: Path, package: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
        if isinstance(node, ast.Import):
            found += [(node.lineno, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            module = resolve_name("." * node.level + (node.module or ""), package)
            found += [(node.lineno, f"{module}.{alias.name}") for alias in node.names]
    return found


def within(target: str, modules: set[str]) -> bool:
    return any(target == module or target.startswith(f"{module}.") for module in modules)


def check(root: Path) -> list[str]:
    diagnostics: list[str] = []
    features = {path.name for path in root.iterdir() if path.is_dir()} - EXEMPT
    for feature in sorted(features):
        package = f"app.{feature}"
        other_features = {f"app.{name}" for name in features - {feature}}
        for path in sorted((root / feature).rglob("*.py")):
            layer = path.stem
            if path.parent != root / feature or layer not in ALLOWED_FILES:
                diagnostics.append(f"{path}: unrecognized feature file; propose a standard before adding a new role")
                continue
            forbidden = {package + name if name.startswith(".") else name for name in FORBIDDEN.get(layer, set())}
            for line, target in imports(path, package):
                if within(target, other_features):
                    diagnostics.append(f"{path}:{line}: {feature} cannot import another feature: {target}")
                elif within(target, forbidden) and not (layer == "service" and within(target, ALLOWED_IN_SERVICE)):
                    diagnostics.append(f"{path}:{line}: {layer} cannot import {target}")
    return diagnostics


if __name__ == "__main__":
    problems = check(Path("src/app"))
    if problems:
        sys.exit("\n".join([*problems, "See docs/standards/structure.md."]))
