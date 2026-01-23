"""
Pytest fixtures for integration testing with FastAPI TestClient.

This module provides fixtures and factories for integration tests that interact
with the full API stack. It includes fixtures for:

1. Database fixtures:
   - reset_integration_db: Resets database before test session

2. Factory fixtures:
   - role_and_door_factory: Create roles and doors via API endpoints
   - user_factory: Create users via API endpoints
   - access_card_factory: Create access cards via API endpoints

All factories return data via API calls, simulating real client interactions.

Usage:
    def test_something(role_and_door_factory, user_factory):
        roles, doors = role_and_door_factory(client, roles=2, doors=3)
        users = user_factory(client, users=2, role_id=roles[0])
"""

import pytest
from assertpy import assert_that
from alembic import command
from alembic.config import Config
from tests.factories.role_factory import build_role_payload
from tests.factories.door_factory import build_door_payload
from tests.factories.user_factory import build_user_payload
from tests.factories.access_card_factory import build_access_card_payload


@pytest.fixture(scope="session", autouse=True)
def reset_integration_db():
    """
    Reset the integration test database before test session starts.

    This fixture runs once per test session and ensures a clean database state.
    It downgrades all migrations to base (empty state) and then upgrades to the
    latest revision, providing a fresh database for all integration tests.

    The fixture is automatically applied (autouse=True) to all tests in this
    scope, so manual inclusion is not necessary.

    Yields:
        None

    Raises:
        Exception: If Alembic configuration file is not found or migrations fail.
    """
    # Load Alembic configuration
    alembic_cfg = Config("alembic.ini")

    # Downgrade to base (empty database)
    command.downgrade(alembic_cfg, "base")

    # Upgrade to the latest revision
    command.upgrade(alembic_cfg, "head")

    yield


@pytest.fixture()
def role_and_door_factory():
    """
    Factory fixture to create roles and doors via API endpoints.

    Returns a callable factory that creates roles and doors by making actual
    HTTP POST requests through the FastAPI TestClient.

    Returns:
        callable: Factory function with signature:
            _factory(client, roles=0, doors=0, prefix="test_integration_") -> tuple

    Example:
        >>> def test_something(client, role_and_door_factory):
        ...     roles, doors = role_and_door_factory(
        ...         client=client,
        ...         roles=2,
        ...         doors=3,
        ...         prefix="test_"
        ...     )
        ...     assert len(roles) == 2
        ...     assert len(doors) == 3
    """
    def _factory(client, roles=0, doors=0, prefix="test_integration_"):
        """
        Internal factory function to create roles and doors via API.

        Args:
            client: FastAPI TestClient instance for making HTTP requests.
            roles (int): Number of roles to create via POST /api/v1/roles/.
                        Defaults to 0.
            doors (int): Number of doors to create via POST /api/v1/doors/.
                        Defaults to 0.
            prefix (str): Prefix for naming test resources.
                         Defaults to "test_integration_".

        Returns:
            tuple: (role_ids, door_ids) - Lists of created resource IDs

        Raises:
            AssertionError: If any API request returns non-201 status code.
        """
        role_ids = []
        door_ids = []

        for _ in range(roles):
            payload = build_role_payload(prefix)
            resp = client.post("/api/v1/roles/", json=payload)
            assert_that(201).described_as(
                "Role create should give status code 201"
            ).is_equal_to(resp.status_code)
            role_ids.append(resp.json()["id"])

        for _ in range(doors):
            payload = build_door_payload(prefix)
            resp = client.post("/api/v1/doors/", json=payload)
            assert resp.status_code == 201

            door_ids.append(resp.json()["id"])

        return role_ids, door_ids

    return _factory


@pytest.fixture()
def user_factory(role_and_door_factory):
    """
    Factory fixture to create users via API endpoints.

    Depends on role_and_door_factory to automatically create roles if needed.

    Returns:
        callable: Factory function with signature:
            _factory(client, users=0, prefix="test_integration_", role_id=None) -> list

    Example:
        >>> def test_something(client, user_factory):
        ...     users = user_factory(
        ...         client=client,
        ...         users=3,
        ...         prefix="test_",
        ...         role_id=1
        ...     )
        ...     assert len(users) == 3
    """
    def _factory(client, users=0, prefix="test_integration_", role_id=None):
        """
        Internal factory function to create users via API.

        Args:
            client: FastAPI TestClient instance for making HTTP requests.
            users (int): Number of users to create via POST /api/v1/users/.
                        Defaults to 0.
            prefix (str): Prefix for naming test resources.
                         Defaults to "test_integration_".
            role_id (int | None): Role ID to assign to users. If None, creates
                                 a new role automatically. Defaults to None.

        Returns:
            list: List of created user response dictionaries from API.

        Raises:
            AssertionError: If any API request returns non-201 status code.
        """
        user_list = []

        if role_id is None:
            roles, _ = role_and_door_factory(
                client=client, roles=1, doors=0, prefix=prefix
            )
            role_id_local = roles[0]
        else:
            role_id_local = role_id

        for _ in range(users):
            payload = build_user_payload(
                prefix=prefix,
                role_id=role_id_local
            )
            resp = client.post("/api/v1/users/", json=payload)
            assert resp.status_code == 201
            user_list.append(resp.json())

        return user_list

    return _factory


@pytest.fixture()
def access_card_factory(user_factory):
    """
    Factory fixture to create access cards via API endpoints.

    Depends on user_factory to automatically create users if needed.

    Returns:
        callable: Factory function with signature:
            _factory(client, cards=0, prefix="test_integration_", user_id=None, is_active=True) -> list

    Example:
        >>> def test_something(client, access_card_factory):
        ...     cards = access_card_factory(
        ...         client=client,
        ...         cards=2,
        ...         prefix="test_",
        ...         is_active=True
        ...     )
        ...     assert len(cards) == 2
    """

    def _factory(
        client,
        cards: int = 0,
        prefix: str = "test_integration_",
        user_id: int | None = None,
        is_active: bool = True,
    ):
        """
        Internal factory function to create access cards via API.

        Args:
            client: FastAPI TestClient instance for making HTTP requests.
            cards (int): Number of access cards to create via POST /api/v1/access-cards/.
                        Defaults to 0.
            prefix (str): Prefix for naming test resources.
                         Defaults to "test_integration_".
            user_id (int | None): User ID to assign cards to. If None, creates
                                 a new user automatically. Defaults to None.
            is_active (bool): Whether the cards should be active.
                             Defaults to True.

        Returns:
            list: List of created access card response dictionaries from API.

        Raises:
            AssertionError: If any API request returns non-201 status code.
        """
        access_cards = []

        # Create user if not provided
        if user_id is None:
            users = user_factory(client=client, users=1, prefix=prefix)
            user_id_local = users[0]["id"]
        else:
            user_id_local = user_id

        for _ in range(cards):
            payload = build_access_card_payload(
                prefix=prefix,
                user_id=user_id_local,
                is_active=is_active,
            )

            resp = client.post("/api/v1/access-cards/", json=payload)

            assert_that(resp.status_code).described_as(
                "Access card creation should return 201"
            ).is_equal_to(201)

            access_cards.append(resp.json())

        return access_cards

    return _factory
