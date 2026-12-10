"""Import the existing todo dataset into PostgreSQL."""

import csv
from pathlib import Path
from uuid import UUID

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    """Create the todos table and import the checkout's existing ordered rows."""
    table = op.create_table(
        "todos",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "pending", "in_progress", "completed", name="todo_status", native_enum=False, create_constraint=True
            ),
            nullable=False,
        ),
        sa.Column("position", sa.Integer(), nullable=False),
    )
    path = Path(__file__).resolve().parents[2] / "data" / "todos.csv"
    with path.open(newline="", encoding="utf-8") as source:
        rows = [
            {"id": UUID(row["id"]), "name": row["name"], "status": row["status"], "position": position}
            for position, row in enumerate(csv.DictReader(source))
        ]
    if rows:
        op.bulk_insert(table, rows)


def downgrade() -> None:
    """Drop the todos table."""
    op.drop_table("todos")
