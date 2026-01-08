"""
Access card model.

Represents a physical access card assigned to a user.
"""

from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


class AccessCard(Base):
    """Access card entity."""

    __tablename__ = "access_cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_uid: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)