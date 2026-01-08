"""
Pytest fixtures for database and services
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base
from app.core.config import Settings



@pytest.fixture(scope="session")
def test_engine():
    """
    Create a new database engine for testing.
    """
    settings = Settings(_env_file=".env.test")
    engine = create_engine(settings.database_url)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session(test_engine):
    """
    Create a new database session for a test.
    """
    Session = sessionmaker(bind=test_engine)
    session = Session()
    try:
        # Provide the session to the test
        yield session
    finally:
        # Rollback any changes made during the test
        session.rollback()
        session.close()
