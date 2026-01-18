"""
Pytest fixtures for database and services (UNIT TESTS ONLY)
"""
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.services.role_service import RoleService
from app.services.door_service import DoorService



@pytest.fixture(scope="session")
def test_engine():
    """
    Create a new database engine for testing.
    """
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL must be set for unit tests")

    engine = create_engine(database_url)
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


@pytest.fixture()
def role_and_door(db_session):
    """
    Create a test role and door for reuse across tests.
    Returns a tuple of (role_id, door_id).
    """
    role = RoleService.create_role(
        db=db_session,
        name="Test Role",
        description="A role for testing"
    )
    door = DoorService.create_door(
        db=db_session,
        name="Test Door",
        floor=1
    )
    return role.id, door.id

