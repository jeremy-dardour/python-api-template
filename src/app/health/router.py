from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import SessionDep
from app.todos.models import Todo

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str


@router.get("/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/ready")
def ready(session: SessionDep) -> HealthResponse:
    """Report readiness only after the backing schema is usable."""
    try:
        _ = session.execute(select(Todo.id).limit(0))
    except SQLAlchemyError as error:
        raise HTTPException(503, detail="Todo storage is unavailable.") from error
    return HealthResponse(status="ok")
