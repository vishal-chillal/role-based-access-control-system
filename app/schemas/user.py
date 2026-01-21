"""
Schema definitions for User management API.
"""

from pydantic import BaseModel, Field, EmailStr
from app.core.constants import UserStatus

class UserCreate(BaseModel):
    """Request schema for creating a new user."""

    name: str = Field(..., 
                          description="Name of the user",
                          min_length=3, max_length=50)
    email: EmailStr = Field(...,
                       description="Email address of the user")
    role_id: int = Field(...,
                         description="ID of the role assigned to the user")
    status: UserStatus = Field(UserStatus.ACTIVE,
                                description="Status of the user")

class UserResponse(BaseModel):
    """Response schema for user information."""

    id: int = Field(..., description="Unique identifier of the user")
    name: str = Field(..., description="Name of the user")
    email: EmailStr = Field(..., description="Email address of the user")
    role_id: int = Field(..., description="ID of the role assigned to the user")
    status: UserStatus = Field(..., description="Status of the user")

class UserUpdateStatus(BaseModel):
    """Request schema for updating user status."""

    status: UserStatus = Field(..., description="New status of the user")