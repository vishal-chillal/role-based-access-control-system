"""
Factory functions for creating access card test data payloads.

This module provides helper functions to generate test data for access card testing.
It ensures consistent, unique access card payloads across unit and integration tests.

Functions:
    build_access_card_payload: Generate a complete access card creation payload.
"""

import uuid


def build_access_card_payload(
    prefix: str = "test_",
    user_id: int = 1,
    is_active: bool = True
) -> dict:
    """
    Build a complete access card creation payload.

    Generates a unique access card payload with auto-generated card UID.
    Ensures no conflicts between test runs.

    Args:
        prefix (str): Prefix for the card UID to identify test context.
                     Defaults to "test_".
        user_id (int): User ID to link the access card to. Defaults to 1.
        is_active (bool): Whether the card is active or deactivated.
                         Defaults to True.

    Returns:
        dict: Complete access card creation payload with:
            - card_uid (str): Unique card UID with prefix and UUID suffix.
            - user_id (int): Associated user ID.
            - is_active (bool): Active status of the card.

    Raises:
        ValueError: If user_id is not a positive integer.

    Example:
        >>> payload = build_access_card_payload(prefix="unit_", user_id=5)
        >>> print(payload)
        {
            'card_uid': 'unit_card-a1b2c3d4e5f6g7h8i9...',
            'user_id': 5,
            'is_active': True
        }
    """
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("user_id must be a positive integer")

    card_uid = f"{prefix}card-" + str(uuid.uuid4())[:30]
    payload = {
        "card_uid": card_uid,
        "user_id": user_id,
        "is_active": is_active
    }
    return payload