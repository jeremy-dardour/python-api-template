from enum import StrEnum
from uuid import UUID

from sqlalchemy import Enum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TodoStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


def _status_values(status_type: type[TodoStatus]) -> list[str]:
    return [member.value for member in status_type]


class Todo(Base):
    """Persistent todo, with its original display order."""

    __tablename__: str = "todos"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
    status: Mapped[TodoStatus] = mapped_column(
        Enum(
            TodoStatus,
            values_callable=_status_values,
            native_enum=False,
            create_constraint=True,
            name="todo_status",
        )
    )
    position: Mapped[int] = mapped_column()
