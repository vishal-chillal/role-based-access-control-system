"""
Factory functions for creating door test data payloads.

This module provides helper functions to generate test data for door-related testing.
It ensures consistent, unique door payloads across unit and integration tests.

Functions:
    build_door_payload: Generate a complete door creation payload with unique names.
"""

import random
import uuid


def build_door_payload(prefix: str = "test_") -> dict:
    """
    Build a complete door creation payload.

    Generates a unique door payload with auto-generated name and random floor
    assignment, ensuring no conflicts between test runs.

    Args:
        prefix (str): Prefix for the door name to identify test context.
                     Defaults to "test_".

    Returns:
        dict: Complete door creation payload with:
            - name (str): Unique door name with UUID suffix.
            - floor (int): Random floor number between 1 and 5.

    Example:
        >>> payload = build_door_payload(prefix="integration_")
        >>> print(payload)
        {
            'name': 'integration_Door-x1y2z3a4',
            'floor': 3
        }
    """
    door_name = f"{prefix}Door-" + str(uuid.uuid4())[:8]
    payload = {
        "name": door_name,
        "floor": random.randint(1, 5),
    }
    return payload
