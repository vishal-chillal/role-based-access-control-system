"""
Schema definitions for access control API.
"""

from pydantic import BaseModel

class AccessCheckRequest(BaseModel):
    """Request schema for access check."""

    card_uid: str
    door_id: int

class AccessCheckResponse(BaseModel):
    """Response schema for access check."""

    access_granted: bool
    reason: str