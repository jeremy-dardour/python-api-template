from alembic import command
from alembic.config import Config


def test_migrations_match_the_models() -> None:
    command.check(Config("alembic.ini"))
