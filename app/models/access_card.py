"""
Access card model.

Represents a physical access card assigned to a user.
The access card is the primary medium for door access checks in the system.
"""

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class AccessCard(Base):
    """
    Access card entity for physical door access.

    Represents an RFID or magnetic access card that is assigned to a user.
    The system checks access by looking up the card's associated user
    and verifying their role-based access permissions.

    Attributes:
        id: Unique identifier for the access card.
        card_uid: Unique identifier string (e.g., RFID UID) for the physical card.
        user_id: Foreign key referencing the User this card is assigned to.
        is_active: Boolean flag indicating if the card is currently active.
    """

    __tablename__ = "access_cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_uid: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
