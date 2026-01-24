"""
Common dependencies for API routes.
"""

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import get_db


def get_db_session() -> Generator[Session, None, None]:
    """
    Dependency to get a database session.

    Yields:
        Session: SQLAlchemy database session.
    """
    yield from get_db()
