from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session


class HealthRepository:
    def __init__(self, session: Session) -> None:
        self._session: Session = session

    def can_connect(self) -> bool:
        """Check whether the database can execute a simple query."""
        try:
            _ = self._session.execute(select(1))
        except SQLAlchemyError:
            return False
        return True
