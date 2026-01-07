"""
Door model.

Represents a physical access point.
"""

from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


class Door(Base):
    """Door entity."""

    __tablename__ = "doors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    floor: Mapped[int]
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=False)