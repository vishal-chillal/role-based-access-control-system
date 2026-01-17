"""
Schema definitions for Door-related API management.
"""

from pydantic import BaseModel, Field

class DoorCreate(BaseModel):
    """Request schema for creating a new door."""

    name: str = Field(..., description="Name of the door",
                       min_length=1, max_length=100)
    floor: int = Field(..., 
                       description="Floor number where the door is located")
    is_restricted: bool = Field(
        False, description="Indicates if the door is restricted access")

class DoorResponse(BaseModel):
    """Response schema for door information."""

    id: int = Field(..., description="Unique identifier of the door")
    name: str = Field(..., description="Name of the door")
    floor: int = Field(...,
                       description="Floor number where the door is located")
    is_restricted: bool = Field(
        False, description="Indicates if the door is restricted access")