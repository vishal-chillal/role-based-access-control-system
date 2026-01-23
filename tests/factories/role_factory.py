"""
Factory functions for creating role test data payloads.

This module provides helper functions to generate test data for role-related
testing. It ensures consistent, unique role payloads across unit and integration tests.

Functions:
    build_role_payload: Generate a complete role creation payload with unique names.
"""

import uuid


def build_role_payload(prefix: str = "test_") -> dict:
    """
    Build a complete role creation payload.

    Generates a unique role payload with auto-generated name and description,
    ensuring no conflicts between test runs.

    Args:
        prefix (str): Prefix for the role name to identify test context.
                     Defaults to "test_".

    Returns:
        dict: Complete role creation payload with:
            - name (str): Unique role name with UUID suffix.
            - description (str): Descriptive text for the role.

    Example:
        >>> payload = build_role_payload(prefix="unit_test_")
        >>> print(payload)
        {
            'name': 'unit_test_Role-a1b2c3d4',
            'description': 'Description for unit_test_Role-a1b2c3d4'
        }
    """
    role_name = f"{prefix}Role-" + str(uuid.uuid4())[:8]
    payload = {
        "name": role_name,
        "description": f"Description for {role_name}"
    }
    return payload