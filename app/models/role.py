"""
Role model.

Represents a logical role in the RBAC system (e.g., Admin, HR, Intern).
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


class Role(Base):
    """
    Role entity for Role-Based Access Control.

    Represents a logical grouping of access permissions. Users are assigned roles,
    and access to doors is determined by whether the user's role has been granted
    access to that door.

    Attributes:
        id: Unique identifier for the role.
        name: Name of the role (unique, max 50 characters).
        description: Optional description of the role's purpose and permissions.
    """

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500))
