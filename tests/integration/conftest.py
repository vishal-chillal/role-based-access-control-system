"""
Pytest fixtures for database and services (INTEGRATION TESTS)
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
    Reset the integration test database before the test session.
    
    This fixture runs once per test session and ensures a clean database state.
    It downgrades all migrations to base (empty state) and then upgrades to the
    latest revision, providing a fresh database for all integration tests.
    
    Yields:
        None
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
    Factory fixture to create roles and doors via API.

    Example:
        role_ids, door_ids = role_and_door_factory(client, roles=2, doors=3)
    """
    def _factory(client, roles=0, doors=0, prefix="test_integration_"):
        """
        Internal factory function to create roles and doors.

        Args:
            client: FastAPI test client
            roles (int): Number of roles to create. Defaults to 0.
            doors (int): Number of doors to create. Defaults to 0.
            prefix (str): Prefix for naming test resources.
                          Defaults to "test_integration_".

        Returns:
            tuple[list[int], list[int]]: A tuple of (role_ids, door_ids)

        Raises:
            AssertionError: If role or door creation fails
        """
        role_ids = []
        door_ids = []

        for _ in range(roles):
            payload = build_role_payload(prefix)
            resp = client.post("/roles/", json=payload)
            assert_that(201).described_as(
                "Role create should give status code 201"
            ).is_equal_to(resp.status_code)
            role_ids.append(resp.json()["id"])

        for _ in range(doors):
            payload = build_door_payload(prefix)
            resp = client.post("/doors/", json=payload)
            assert resp.status_code == 201
            
            door_ids.append(resp.json()["id"])

        return role_ids, door_ids

    return _factory

@pytest.fixture()
def user_factory(role_and_door_factory):
    """
    Factory fixture to create users via API.

    Example:
        users = user_factory(client, users=2, role_id=role_id)
    """
    def _factory(client, users=0, prefix="test_integration_", role_id=None):
        """
        Internal factory function to create users.
        
        Args:
            client: FastAPI test client
            users (int): Number of users to create. Defaults to 0.
            prefix (str): Prefix for naming test resources. Defaults to "test_integration_".
            role_id (int | None): Role ID to assign to users. If None, creates a new role. Defaults to None.
        
        Returns:
            list[dict]: List of created user response dictionaries
        
        Raises:
            AssertionError: If user creation fails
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
            resp = client.post("/users/", json=payload)
            assert resp.status_code == 201
            user_list.append(resp.json())

        return user_list

    return _factory

@pytest.fixture()
def access_card_factory(user_factory):
    """
    Factory fixture to create access cards via API.

    Example:
        cards = access_card_factory(client, cards=2)
        cards = access_card_factory(client, cards=1, user_id=user_id)
    """

    def _factory(
        client,
        cards: int = 0,
        prefix: str = "test_integration_",
        user_id: int | None = None,
        is_active: bool = True,
    ):
        """
        Internal factory function to create access cards.
        
        Args:
            client: FastAPI test client
            cards (int): Number of access cards to create. Defaults to 0.
            prefix (str): Prefix for naming test resources. Defaults to "test_integration_".
            user_id (int | None): User ID to assign cards to. If None, creates a new user. Defaults to None.
            is_active (bool): Whether the cards are active. Defaults to True.
        
        Returns:
            list[dict]: List of created access card response dictionaries
        
        Raises:
            AssertionError: If access card creation fails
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

            resp = client.post("/access-cards/", json=payload)

            assert_that(resp.status_code).described_as(
                "Access card creation should return 201"
            ).is_equal_to(201)

            access_cards.append(resp.json())

        return access_cards

    return _factory