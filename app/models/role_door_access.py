"""
Role to door access mapping.

Represents the core RBAC relationship: which roles have access to which doors.
"""

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class RoleDoorAccess(Base):
    """
    Role-to-door access mapping for RBAC.

    Represents the authorization relationship between a Role and a Door.
    If a role has an entry in this table for a door, any user with that role
    can access the door (subject to user status checks).

    Attributes:
        id: Unique identifier for the mapping.
        role_id: Foreign key referencing the Role.
        door_id: Foreign key referencing the Door.
    """

    __tablename__ = "role_door_access"
    __table_args__ = (
        UniqueConstraint("role_id", "door_id", name="uq_role_door"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    door_id: Mapped[int] = mapped_column(ForeignKey("doors.id"), nullable=False)
