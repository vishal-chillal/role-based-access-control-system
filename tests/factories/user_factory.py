"""
Helper factory functions for creating user payloads for testing.
"""

import uuid
from app.core.constants import UserStatus

def build_user_payload(prefix: str = "test_", 
                       role_id: int = 1, status: str = UserStatus.ACTIVE):
    """Helper function to build a user creation payload."""
    name = f"{prefix}User-" + str(uuid.uuid4())[:8]
    email = f"{name.lower()}@example.com"
    payload = {
        "name": name,
        "email": email,
        "role_id": role_id,
        "status": status
    }
    return payload