"""
Door model.

Represents a physical access point in the office.
"""

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Door(Base):
    """
    Door entity representing a physical access point.

    Represents a physical door or access point in the building.
    Access to doors is controlled through role-based access mappings.

    Attributes:
        id: Unique identifier for the door.
        name: Display name of the door (max 100 characters).
        floor: Floor number where the door is located.
        is_restricted: Boolean flag indicating if this is a restricted access door.
    """

    __tablename__ = "doors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    floor: Mapped[int] = mapped_column(nullable=False)
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=False)
