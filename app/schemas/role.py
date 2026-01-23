"""
Schema definitions for role management API.

Provides Pydantic models for validating role requests
and responses throughout the system.
"""

from pydantic import BaseModel, Field


class RoleCreate(BaseModel):
    """Request schema for creating a new role.

    Attributes:
        name: Unique name of the role (e.g., 'Admin', 'HR', 'Intern').
        description: Optional description of the role's purpose and permissions.
    """

    name: str = Field(
        ...,
        description="Unique name of the role",
        min_length=1,
        max_length=50
    )
    description: str | None = Field(
        None,
        description="Optional description of role purpose",
        max_length=500
    )


class RoleResponse(BaseModel):
    """Response schema for role information.

    Attributes:
        id: Unique identifier of the role.
        name: Name of the role.
        description: Description of the role's purpose and permissions.
    """

    id: int = Field(
        ...,
        description="Unique identifier of the role"
    )
    name: str = Field(
        ...,
        description="Name of the role",
        min_length=1,
        max_length=50
    )
    description: str | None = Field(
        None,
        description="Description of role purpose",
        max_length=500
    )
