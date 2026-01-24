"""
Schema definitions for access control API.
"""

from pydantic import BaseModel, ConfigDict, Field


class AccessCheckRequest(BaseModel):
    """Request schema for access check."""

    card_uid: str = Field(
        ..., description="Unique identifier of the access card", min_length=1
    )
    door_id: int = Field(
        ..., description="Identifier of the door to access", gt=0
    )


class AccessCheckResponse(BaseModel):
    """Response schema for access check."""

    access_granted: bool
    reason: str = Field(..., description="Reason for access decision")
    model_config = ConfigDict(from_attributes=True)
