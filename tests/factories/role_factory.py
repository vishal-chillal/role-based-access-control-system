"""
Helper factory functions for creating role payloads for testing.
"""

import uuid

def build_role_payload(prefix: str = "test_"):
    """Helper function to build a role creation payload."""
    role_name = f"{prefix}Role-" + str(uuid.uuid4())[:8]
    payload = {
        "name": role_name,
        "description": f"Description for {role_name}"
    }
    return payload