from collections.abc import Generator
from typing import ClassVar

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from psycopg import sql
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import NullPool, create_engine, text

from app.core.config import get_settings
from app.model_registry import Base


class ComposeDatabase(BaseSettings):
    """Read the variables and defaults that compose.yaml uses."""

    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=".env", env_ignore_empty=True, extra="ignore"
    )

    postgres_db: str = "app"
    postgres_host_port: int = 5441


@pytest.fixture(scope="session")
def database_url() -> str:
    """Recreate and migrate a database that only the tests use."""
    compose = ComposeDatabase()
    server = f"app:local@127.0.0.1:{compose.postgres_host_port}"
    name = f"{compose.postgres_db}_test"
    with psycopg.connect(f"postgresql://{server}/postgres", autocommit=True) as admin:
        _ = admin.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(name)))
        _ = admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))

    url = f"postgresql+psycopg://{server}/{name}"
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DATABASE_URL", url)
        get_settings.cache_clear()
        command.upgrade(Config("alembic.ini"), "head")
    return url


@pytest.fixture(autouse=True)
def empty_tables(database_url: str) -> Generator[None]:
    """Empty every mapped table after each test."""
    yield
    engine = create_engine(database_url, poolclass=NullPool)
    tables = ", ".join(engine.dialect.identifier_preparer.format_table(table) for table in Base.metadata.sorted_tables)
    with engine.begin() as connection:
        _ = connection.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
