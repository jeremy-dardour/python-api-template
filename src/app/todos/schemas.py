from uuid import UUID

from pydantic import BaseModel

from app.todos.models import TodoStatus


class TodoRead(BaseModel):
    id: UUID
    name: str
    status: TodoStatus
