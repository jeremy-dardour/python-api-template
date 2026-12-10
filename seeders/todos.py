"""Insert sample Todos or import a CSV, preserving rows already present."""

import argparse
import csv
from collections.abc import Iterator
from pathlib import Path
from uuid import UUID

from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert

from app.core.config import get_settings
from app.todos.models import Todo, TodoStatus

_SAMPLE_TODOS = (
    ("3f2504e0-4f89-11d3-9a0c-0305e82c3301", "Buy groceries", "pending"),
    ("6ba7b810-9dad-11d1-80b4-00c04fd430c8", "Write tests", "in_progress"),
    ("6ba7b811-9dad-11d1-80b4-00c04fd430c8", "Deploy to production", "completed"),
)


def _rows(path: Path | None) -> Iterator[tuple[str, str, str]]:
    if path is None:
        yield from _SAMPLE_TODOS
        return

    with path.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            yield row["id"], row["name"], row["status"]


def seed(path: Path | None = None) -> None:
    """Import Todos in one transaction using their UUIDs and row order."""
    engine = create_engine(get_settings().require_database_url())
    try:
        with engine.begin() as connection:
            statement = insert(Todo).on_conflict_do_nothing(index_elements=[Todo.id])
            for position, (identifier, name, status) in enumerate(_rows(path)):
                _ = connection.execute(
                    statement.values(id=UUID(identifier), name=name, status=TodoStatus(status), position=position)
                )
    finally:
        engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("csv_path", type=Path, nargs="?")
    seed(parser.parse_args().csv_path)
