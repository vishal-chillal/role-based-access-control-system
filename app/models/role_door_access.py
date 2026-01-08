"""
Role to door access mapping.
"""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


class RoleDoorAccess(Base):
    """Role-door access mapping."""

    __tablename__ = "role_door_access"

    id: Mapped[int] = mapped_column(primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    door_id: Mapped[int] = mapped_column(ForeignKey("doors.id"), nullable=False)