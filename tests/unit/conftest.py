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
from app.services.user_service import UserService
from app.services.access_card_service import AccessCardService
from tests.factories.door_factory import build_door_payload
from tests.factories.role_factory import build_role_payload
from tests.factories.user_factory import build_user_payload
from tests.factories.access_card_factory import build_access_card_payload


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
        

@pytest.fixture()
def user_factory(db_session, role_and_door_factory):
    """
    Factory fixture to create users.
    
    Usage:
        users = user_factory(users=3)
        users = user_factory(users=2, role_id=existing_role_id)
    """

    def _factory_create(
        users: int = 0,
        prefix: str = "unit_test_",
        role_id: int | None = None,
    ):
        """
        Create specific number of users with given prefix using role id.
        Args:
            users (int): Number of users to create.
            prefix (str): Prefix for the names of users and role(if role id is not passed)
            role_id (int): Role ID to be used in the user creation.
        Returns:
            List of users
        """
        created_users = []

        # Create role automatically if not provided
        if role_id is None:
            roles, _ = role_and_door_factory(roles=1, doors=0, prefix=prefix)
            role_id_local = roles[0].id
        else:
            role_id_local = role_id

        for _ in range(users):
            payload = build_user_payload(
                prefix=prefix,
                role_id=role_id_local,
            )
            user = UserService.create_user(db=db_session, **payload)
            created_users.append(user)

        return created_users

    return _factory_create


@pytest.fixture()
def access_card_factory(db_session, user_factory):
    """
    Factory fixture to create access cards.

    Usage:
        cards = access_card_factory(cards=2)
        cards = access_card_factory(cards=1, user_id=user.id)
    """

    def _factory_create(
        cards: int = 0,
        prefix: str = "unit_test_",
        user_id: int | None = None,
        is_active: bool = True,
    ):
        created_cards = []

        # Create user automatically if not provided
        if user_id is None:
            users = user_factory(users=1, prefix=prefix)
            user_id_local = users[0].id
        else:
            user_id_local = user_id

        for _ in range(cards):
            payload = build_access_card_payload(
                prefix=prefix,
                user_id=user_id_local,
                is_active=is_active,
            )

            card = AccessCardService.create_access_card(
                db=db_session,
                card_uid=payload["card_uid"],
                user_id=payload["user_id"],
                is_active=payload["is_active"],
            )

            created_cards.append(card)

        return created_cards, user_id_local

    return _factory_create

