"""
Helper factory functions for creating door payloads for testing.
"""
import uuid
import random

def build_door_payload(prefix: str = "test_"):
    """Helper function to build a door creation payload."""
    door_name = f"{prefix}Door-" + str(uuid.uuid4())[:8]
    payload = {
        "name": door_name,
        "floor": random.randint(1, 5),
    }
    return payload