"""
Pytest fixtures for database and services (UNIT TESTS ONLY)
"""
import os
import pytest
from alembic import command
from alembic.config import Config
from tests.factories.role_factory import build_role_payload
from tests.factories.door_factory import build_door_payload


@pytest.fixture(scope="session", autouse=True)
def reset_integration_db():
    """
    Reset the integration test database before the test session.
    This fixture runs once per test session.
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
    def _factory(client, roles=0, doors=0, prefix="Integration"):
        role_ids = []
        door_ids = []

        for _ in range(roles):
            payload = build_role_payload(prefix)
            resp = client.post("/roles/", json=payload)
            assert resp.status_code == 201
            role_ids.append(resp.json()["id"])

        for _ in range(doors):
            payload = build_door_payload(prefix)
            resp = client.post("/doors/", json=payload)
            assert resp.status_code == 201
            door_ids.append(resp.json()["id"])

        return role_ids, door_ids

    return _factory
