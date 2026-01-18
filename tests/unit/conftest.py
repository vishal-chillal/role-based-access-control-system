"""
Pytest fixtures for database and services (UNIT TESTS ONLY)
"""
import os
import uuid
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.services.role_service import RoleService
from app.services.door_service import DoorService
from app.models.role import Role
from app.models.door import Door
from app.models.role_door_access import RoleDoorAccess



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
    Tracks created roles and doors for cleanup after tests.
    created_roles = []
    created_doors = []
    """
    
    created_roles = []
    created_doors = []
    
    def _factory_create(roles: int = 0,
                        doors: int = 0,
                        prefix: str = "Test_"):
        role_list = []
        door_list = []
        if roles:
            for _ in range(roles):
                role_name = f"{prefix}Role-" + str(uuid.uuid4())[:8]
                role = RoleService.create_role(
                    db=db_session,
                    name=role_name,
                    description=f"Role for {role_name}"
                )
                created_roles.append(role)
                role_list.append(role)
        if doors:
            for _ in range(doors):
                door_info = {
                    "name": f"{prefix}Door-" + str(uuid.uuid4())[:8],
                    "floor": 1,
                    "is_restricted": False
                }
                door = DoorService.create_door(
                    db=db_session,
                    name=door_info["name"],
                    floor=door_info["floor"],
                    is_restricted=door_info["is_restricted"]
                )
                created_doors.append(door)
                door_list.append(door)
        return role_list, door_list
    yield _factory_create
    # Cleanup created roles and doors after test
    db_session.query(RoleDoorAccess).delete()
    db_session.commit()
    for role in created_roles:
        db_session.delete(role)
    for door in created_doors:
        db_session.delete(door)
    db_session.commit()
 