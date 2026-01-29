"""
Service module for handling door operations.
Provides functionalities to create, retrieve, and delete doors.

"""

from sqlalchemy.orm import Session

from app.core.constants import DoorManagementReason
from app.core.logging import get_logger
from app.models.door import Door
from app.models.role_door_access import RoleDoorAccess

logger = get_logger(__name__)


class DoorService:
    """Service class for managing doors."""

    @staticmethod
    def create_door(
        db: Session, name: str, floor: int, is_restricted: bool = False
    ) -> Door | str:
        """
        Create a new door in the database.

        Args:
            db: Database session.
            name: Display name of the door.
            floor: Floor number where the door is located.
            is_restricted: Whether this is a restricted access door (default: False).

        Returns:
            The created Door instance, or DOOR_ALREADY_EXISTS error reason string.
        """
        logger.info("Door creation initiated: name=%s, floor=%d", name, floor)
        existing_door = db.query(Door).filter(Door.name == name).first()
        if existing_door:
            logger.warning(
                "Door creation failed: door with name [%s] already exists", name
            )
            return DoorManagementReason.DOOR_ALREADY_EXISTS
        new_door = Door(name=name, floor=floor, is_restricted=is_restricted)
        db.add(new_door)
        db.commit()
        db.refresh(new_door)
        logger.info(
            "Door created successfully: id=%d, name=%s",
            new_door.id,
            new_door.name,
        )
        return new_door

    @staticmethod
    def get_door_by_id(db: Session, door_id: int) -> Door | str:
        """
        Retrieve a door by its ID.

        Args:
            db: Database session.
            door_id: ID of the door to retrieve.

        Returns:
            The Door instance if found, or DOOR_NOT_FOUND error reason string.
        """
        logger.info("Door retrieval initiated: id=%d", door_id)
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning(
                "Door retrieval failed: door with id [%d] not found", door_id
            )
            return DoorManagementReason.DOOR_NOT_FOUND
        logger.info(
            "Door retrieved successfully: id=%d, name=%s", door.id, door.name
        )
        return door

    @staticmethod
    def delete_door(db: Session, door_id: int) -> bool | str:
        """
        Delete a door by its ID.

        Args:
            db: Database session.
            door_id: ID of the door to delete.

        Returns:
            True if deletion was successful, or DOOR_NOT_FOUND error reason string.
        """
        logger.info("Door deletion initiated: id=%d", door_id)
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning(
                "Door deletion failed: door with id [%d] not found", door_id
            )
            return DoorManagementReason.DOOR_NOT_FOUND
        else:
            # check if door is linked to role, delete the linking
            db.query(RoleDoorAccess).filter(
                RoleDoorAccess.door_id == door_id
            ).delete(synchronize_session=False)
            db.commit()
        db.delete(door)
        db.commit()
        logger.info("Door deleted successfully: id=%d", door_id)
        return True

    @staticmethod
    def list_doors(db: Session, limit: int = 10, offset: int = 0) -> list[Door]:
        """
        List all doors in the database with pagination.

        Args:
            db: Database session.
            limit: Maximum number of doors to return (default: 10).
            offset: Number of doors to skip for pagination (default: 0).

        Returns:
            List of Door instances, paginated according to limit and offset.
        """
        logger.info("Listing all doors")
        # handle negative limit and offset
        limit = max(0, limit)
        offset = max(0, offset)
        doors = db.query(Door).offset(offset).limit(limit).all()
        logger.info("Total doors found: %d", len(doors))
        return doors
