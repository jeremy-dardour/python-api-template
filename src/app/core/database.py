from collections.abc import AsyncGenerator, Iterator, Mapping
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Metadata shared by mapped models and Alembic."""


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None]:
    """Own one connection pool per application process."""
    engine = create_engine(
        get_settings().require_database_url(),
        pool_pre_ping=True,
        # The defaults, 30 and 130 seconds, hold a worker thread long after most callers have given up.
        pool_timeout=5,
        connect_args={"connect_timeout": 5},
        # Query values can hold personal data, and a failed query is logged with its traceback.
        hide_parameters=True,
    )
    application.state.engine = engine
    try:
        yield
    finally:
        engine.dispose()


def _get_engine(scope: Mapping[str, object]) -> Engine:
    application = scope.get("app")
    if not isinstance(application, FastAPI):
        raise RuntimeError("The database session requires a FastAPI application")
    engine: object = getattr(application.state, "engine", None)
    if not isinstance(engine, Engine):
        raise RuntimeError("The application lifespan did not initialize the database engine")
    return engine


def get_session(request: Request) -> Iterator[Session]:
    """Close the request session and roll back unfinished work on exit."""
    with Session(_get_engine(request.scope)) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
