"""
Schema definations for access card management API.
"""

from pydantic import BaseModel, Field

class AccessCardCreate(BaseModel):
    """Request schema for creating a new access card entry."""
    
    card_uid: str = Field(..., description="Unique id for card", len=100)
    user_id: int = Field(..., description="ID of the user assigned to the card")
    is_active: bool = Field(
        False, description="Indicates if the state of access card")
    
class AccessCardResponse(BaseModel):
    """Response schema for access card imformation."""
    id: int = Field(..., description="Unique identifier of the user")
    card_uid: str = Field(..., description="Unique id for card", len=100)
    user_id: int = Field(..., description="ID of the user assigned to the card")
    is_active: bool = Field(
        False, description="Indicates if the state of access card")

class AccessCardStatusUpdate(BaseModel):
    """Request schema for updating status of access card."""
    is_active: bool = Field(
        False, description="Indicates if the state of access card")
