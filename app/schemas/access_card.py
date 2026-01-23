"""
Schema definitions for access card management API.

Provides Pydantic models for validating access card requests
and responses throughout the system.
"""

from pydantic import BaseModel, Field


class AccessCardCreate(BaseModel):
    """Request schema for creating a new access card.

    Attributes:
        card_uid: Unique RFID/NFC identifier for the physical access card.
        user_id: ID of the user to assign this card to.
        is_active: Whether the card is initially active (default: False).
    """

    card_uid: str = Field(
        ...,
        description="Unique RFID/NFC identifier",
        min_length=1,
        max_length=100
    )
    user_id: int = Field(
        ...,
        description="ID of the user to assign this card to",
        gt=0
    )
    is_active: bool = Field(
        False,
        description="Whether the card is initially active"
    )


class AccessCardResponse(BaseModel):
    """Response schema for access card information.

    Attributes:
        id: Unique identifier of the access card.
        card_uid: Unique RFID/NFC identifier for the physical access card.
        user_id: ID of the user this card is assigned to.
        is_active: Whether the card is currently active.
    """

    id: int = Field(
        ...,
        description="Unique identifier of the access card"
    )
    card_uid: str = Field(
        ...,
        description="Unique RFID/NFC identifier",
        min_length=1,
        max_length=100
    )
    user_id: int = Field(
        ...,
        description="ID of the user assigned to this card",
        gt=0
    )
    is_active: bool = Field(
        ...,
        description="Whether the card is currently active"
    )


class AccessCardStatusUpdate(BaseModel):
    """Request schema for updating access card active status.

    Attributes:
        is_active: New active state for the access card (True/False).
    """

    is_active: bool = Field(
        ...,
        description="New active state for the access card"
    )
