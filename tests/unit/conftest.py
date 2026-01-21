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
from tests.factories.door_factory import build_door_payload
from tests.factories.role_factory import build_role_payload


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
    connection = test_engine.connect()
    transaction = connection.begin()
    
    Session = sessionmaker(bind=test_engine)
    session = Session()
    try:
        # Provide the session to the test
        yield session
    finally:
        # Rollback any changes made during the test
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def role_and_door_factory(db_session):
    """
    Factory fixture to create roles and/or doors.
    Returns a function that can be called to create roles and doors.
    Usage:
        roles, doors = role_and_door_factory(roles=2, doors=3, prefix="test_")
    Returns:
        tuple: (list of Role instances, list of Door instances)
    """

    def _factory_create(roles: int = 0,
                        doors: int = 0,
                        prefix: str = "unit_test_"):
        """
        Create specified number of roles and doors with a given prefix.
        Args:
            roles (int): Number of roles to create.
            doors (int): Number of doors to create.
            prefix (str): Prefix for the names of roles and doors.
        Returns:
            tuple: (list of Role instances, list of Door instances)
        """
        role_list = []
        door_list = []
        for _ in range(roles):
            payload = build_role_payload(prefix)
            role_list.append(
                RoleService.create_role(db=db_session, **payload)
            )

        for _ in range(doors):
            payload = build_door_payload(prefix)
            door_list.append(
                DoorService.create_door(db=db_session, **payload)
            )

        return role_list, door_list
    return _factory_create