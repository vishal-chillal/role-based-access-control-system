"""
Database session and engine setup.
"""

from collections.abc import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

_engine: Engine | None = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        assert settings.database_url is not None, "DATABASE_URL must be set"
        _engine = create_engine(settings.database_url)
    return _engine


SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    pass


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session.
    """
    db = SessionLocal(bind=get_engine())
    try:
        yield db
    finally:
        db.close()
