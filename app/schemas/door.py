"""
Schema definitions for door management API.

Provides Pydantic models for validating door requests
and responses throughout the system.
"""

from pydantic import BaseModel, Field


class DoorCreate(BaseModel):
    """Request schema for creating a new door.

    Attributes:
        name: Display name of the door (e.g., 'Server Room', 'Main Gate').
        floor: Floor number where the door is located.
        is_restricted: Whether this is a restricted access door (default: False).
    """

    name: str = Field(
        ...,
        description="Name of the door",
        min_length=1,
        max_length=100
    )
    floor: int = Field(
        ...,
        description="Floor number where the door is located",
        ge=1
    )
    is_restricted: bool = Field(
        False,
        description="Whether this is a restricted access door"
    )


class DoorResponse(BaseModel):
    """Response schema for door information.

    Attributes:
        id: Unique identifier of the door.
        name: Display name of the door.
        floor: Floor number where the door is located.
        is_restricted: Whether this is a restricted access door.
    """

    id: int = Field(
        ...,
        description="Unique identifier of the door"
    )
    name: str = Field(
        ...,
        description="Name of the door",
        min_length=1,
        max_length=100
    )
    floor: int = Field(
        ...,
        description="Floor number where the door is located",
        ge=1
    )
    is_restricted: bool = Field(
        ...,
        description="Whether this is a restricted access door"
    )