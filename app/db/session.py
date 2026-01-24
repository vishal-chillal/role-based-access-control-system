"""
Database session and engine setup.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(settings.database_url)
    return _engine


SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    pass


def get_db():
    """
    FastAPI dependency that provides a database session.
    """
    db = SessionLocal(bind=get_engine())
    try:
        yield db
    finally:
        db.close()
