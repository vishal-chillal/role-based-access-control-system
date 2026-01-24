"""
User model.

Represents any person in the system who can be granted access.
"""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class User(Base):
    """
    User entity in the access control system.

    Represents a person (employee, contractor, etc.) who can be assigned access cards
    and roles. Access permissions are derived from the user's assigned role
    and their active status.

    Attributes:
        id: Unique identifier for the user.
        name: Full name of the user (max 100 characters).
        email: Email address of the user (unique, max 100 characters).
        role_id: Foreign key referencing the Role assigned to this user.
        status: Current status of the user ('active', 'inactive', or 'terminated').
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active")
