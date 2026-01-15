"""
Schema definitions for role management API.
"""

from pydantic import BaseModel, Field


class RoleCreate(BaseModel):
    """Request schema for creating a new role."""

    name: str = Field(..., description="Name of the role", min_length=1, max_length=50)
    description: str | None = Field(None, description="Description of the role", max_length=255)

class RoleResponse(BaseModel):
    """Response schema for role information."""

    id: int = Field(..., description="Unique identifier of the role")
    name: str = Field(..., description="Name of the role")
    description: str | None = Field(None, description="Description of the role")
