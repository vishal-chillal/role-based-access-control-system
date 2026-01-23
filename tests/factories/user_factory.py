"""
Factory functions for creating user test data payloads.

This module provides helper functions to generate test data for user-related testing.
It ensures consistent, unique user payloads across unit and integration tests.

Functions:
    build_user_payload: Generate a complete user creation payload with unique names and emails.
"""

import uuid
from app.core.constants import UserStatus


def build_user_payload(
    prefix: str = "test_",
    role_id: int = 1,
    status: str = UserStatus.ACTIVE
) -> dict:
    """
    Build a complete user creation payload.

    Generates a unique user payload with auto-generated name and corresponding email.
    Useful for creating multiple test users without conflicts.

    Args:
        prefix (str): Prefix for the user name to identify test context.
                     Defaults to "test_".
        role_id (int): Role ID to assign to the user. Defaults to 1.
        status (str): User status (ACTIVE, INACTIVE, TERMINATED).
                     Defaults to UserStatus.ACTIVE.

    Returns:
        dict: Complete user creation payload with:
            - name (str): Unique user name with UUID suffix.
            - email (str): Corresponding email derived from name.
            - role_id (int): Role ID for the user.
            - status (str): User status (ACTIVE, INACTIVE, or TERMINATED).

    Raises:
        ValueError: If role_id is not a positive integer.

    Example:
        >>> payload = build_user_payload(prefix="unit_", role_id=2)
        >>> print(payload)
        {
            'name': 'unit_User-a1b2c3d4',
            'email': 'unit_user-a1b2c3d4@example.com',
            'role_id': 2,
            'status': 'active'
        }
    """
    if not isinstance(role_id, int) or role_id <= 0:
        raise ValueError("role_id must be a positive integer")

    name = f"{prefix}User-" + str(uuid.uuid4())[:8]
    email = f"{name.lower()}@example.com"
    payload = {
        "name": name,
        "email": email,
        "role_id": role_id,
        "status": status
    }
    return payload