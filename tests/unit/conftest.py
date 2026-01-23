"""
Pytest fixtures for unit testing with database isolation.

This module provides fixtures for unit tests that interact with services
directly using a real database. It includes:

1. Database fixtures:
   - test_engine: Creates test database engine for session scope
   - db_session: Provides transactional database session with automatic rollback

2. Factory fixtures:
   - role_and_door_factory: Create roles and doors via service layer
   - user_factory: Create users via service layer
   - access_card_factory: Create access cards via service layer

All factories interact with service layer directly (no HTTP), allowing
isolated service unit testing. Database transactions are rolled back after
each test to ensure test isolation.

Usage:
    def test_something(db_session, role_and_door_factory):
        roles, doors = role_and_door_factory(roles=2, doors=3)
        assert len(roles) == 2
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
    Create a test database engine for the test session.

    Creates a fresh database engine using DATABASE_URL environment variable.
    Creates all tables based on ORM models, then cleans up after session.

    Returns:
        Engine: SQLAlchemy engine connected to test database.

    Raises:
        RuntimeError: If DATABASE_URL environment variable is not set.

    Note:
        Fixture has session scope, so database is only created once per
        test session. Individual tests get isolated sessions via db_session fixture.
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
    Provide a transactional database session for a single test.

    Creates a new connection and transaction for each test. The transaction
    is automatically rolled back after the test completes, ensuring test
    isolation and no data leakage between tests.

    Args:
        test_engine: Engine fixture from test_engine.

    Yields:
        Session: SQLAlchemy session connected to test database.

    Note:
        Each test gets a fresh session with automatic rollback. This ensures
        tests do not affect each other's data.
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
    Factory fixture to create roles and doors via service layer.

    Creates roles and doors by calling service methods directly, bypassing
    HTTP layer. Allows isolated unit testing of service layer.

    Returns:
        callable: Factory function with signature:
            _factory(roles=0, doors=0, prefix="unit_test_") -> tuple

    Example:
        >>> def test_something(db_session, role_and_door_factory):
        ...     roles, doors = role_and_door_factory(roles=2, doors=3)
        ...     assert len(roles) == 2
        ...     assert roles[0].name.startswith("unit_test_")
    """

    def _factory_create(roles: int = 0,
                        doors: int = 0,
                        prefix: str = "unit_test_"):
        """
        Internal factory function to create roles and doors.

        Args:
            roles (int): Number of roles to create via RoleService.create_role.
                        Defaults to 0.
            doors (int): Number of doors to create via DoorService.create_door.
                        Defaults to 0.
            prefix (str): Prefix for the names of roles and doors.
                         Defaults to "unit_test_".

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
    Factory fixture to create users via service layer.

    Creates users by calling UserService methods directly. Automatically
    creates a role if not provided.

    Returns:
        callable: Factory function with signature:
            _factory(users=0, prefix="unit_test_", role_id=None) -> list

    Example:
        >>> def test_something(db_session, user_factory):
        ...     users = user_factory(users=3, prefix="test_")
        ...     assert len(users) == 3
        ...     assert users[0].role_id is not None
    """

    def _factory_create(
        users: int = 0,
        prefix: str = "unit_test_",
        role_id: int | None = None,
    ):
        """
        Internal factory function to create users.

        Args:
            users (int): Number of users to create via UserService.create_user.
                        Defaults to 0.
            prefix (str): Prefix for the names of users and auto-created roles.
                         Defaults to "unit_test_".
            role_id (int | None): Role ID to assign to users. If None,
                                 creates a new role automatically.
                                 Defaults to None.

        Returns:
            list: List of created User instances.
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
    Factory fixture to create access cards via service layer.

    Creates access cards by calling AccessCardService methods directly.
    Automatically creates a user if not provided.

    Returns:
        callable: Factory function with signature:
            _factory(cards=0, prefix="unit_test_", user_id=None, is_active=True) -> tuple

    Example:
        >>> def test_something(db_session, access_card_factory):
        ...     cards, user_id = access_card_factory(cards=2, is_active=True)
        ...     assert len(cards) == 2
        ...     assert cards[0].user_id == user_id
    """

    def _factory_create(
        cards: int = 0,
        prefix: str = "unit_test_",
        user_id: int | None = None,
        is_active: bool = True,
    ):
        """
        Internal factory function to create access cards.

        Args:
            cards (int): Number of access cards to create via
                        AccessCardService.create_access_card.
                        Defaults to 0.
            prefix (str): Prefix for naming test resources.
                         Defaults to "unit_test_".
            user_id (int | None): User ID to assign cards to. If None,
                                 creates a new user automatically.
                                 Defaults to None.
            is_active (bool): Whether the cards should be active.
                             Defaults to True.

        Returns:
            tuple: (list of created AccessCard instances, associated user_id)
        """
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
