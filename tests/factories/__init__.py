"""
Test data factory module.

This module consolidates all test data factory functions for creating
consistent test payloads across unit and integration tests.

Exported Functions:
    - build_role_payload: Create test role payloads
    - build_door_payload: Create test door payloads
    - build_user_payload: Create test user payloads
    - build_access_card_payload: Create test access card payloads

Usage:
    from tests.factories import build_role_payload, build_user_payload
    role_payload = build_role_payload(prefix="test_")
    user_payload = build_user_payload(prefix="test_", role_id=1)
"""

from tests.factories.role_factory import build_role_payload
from tests.factories.door_factory import build_door_payload
from tests.factories.user_factory import build_user_payload
from tests.factories.access_card_factory import build_access_card_payload

__all__ = [
    "build_role_payload",
    "build_door_payload",
    "build_user_payload",
    "build_access_card_payload",
]
