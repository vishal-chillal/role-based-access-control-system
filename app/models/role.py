"""
Role model.

Represents a logical role in the RBAC system
(e.g., Admin, HR, Intern).
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


class Role(Base):
    """Role entity."""

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str | None]
