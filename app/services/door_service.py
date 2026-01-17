"""
Service module for handling door operations.
Provides functionalities to create, retrieve, and delete doors.

"""

from sqlalchemy.orm import Session
from app.models.door import Door
from app.core.constants import DoorManagementReason
from app.core.logging import get_logger

logger = get_logger(__name__)


class DoorService:
    """Service class for managing doors."""

    @staticmethod
    def create_door(db: Session, name: str, floor: int, is_restricted: bool = False):
        """
        Create a new door in the database.

        Args:
            db (Session): Database session.
            name (str): Name of the door.
            floor (int): Floor number where the door is located.
            is_restricted (bool): Indicates if the door is restricted access.

        Returns:
            Door | str: The created door or a reason string if creation failed.
        """
        logger.info("Door creation initiated: name=%s, floor=%d", name, floor)
        existing_door = db.query(Door).filter(Door.name == name).first()
        if existing_door:
            err_msg = f"Door creation failed: door \
                with name [{name}] already exists"
            logger.warning(err_msg)
            print(  err_msg  )
            return DoorManagementReason.DOOR_ALREADY_EXISTS
        new_door = Door(
            name=name,
            floor=floor,
            is_restricted=is_restricted
        )
        db.add(new_door)
        db.commit()
        db.refresh(new_door)
        success_msg = f"Door created successfully: \
            id={new_door.id}, name={new_door.name}"
        print(  success_msg  )
        logger.info(success_msg)
        return new_door
    
    @staticmethod
    def get_door_by_id(db: Session, door_id: int) -> Door | str:
        """
        Retrieve a door by its ID.

        Args:
            db (Session): Database session.
            door_id (int): ID of the door.

        Returns:
            Door | str: The door if found, else a reason string.
        """
        logger.info("Door retrieval initiated: id=%d", door_id)
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning("Door retrieval failed: door with id [%d] not found", door_id)
            return DoorManagementReason.DOOR_NOT_FOUND
        logger.info("Door retrieved successfully: id=%d, name=%s", door.id, door.name)
        return door
    
    @staticmethod
    def delete_door(db: Session, door_id: int) -> bool | str:
        """
        Delete a door by its ID.

        Args:
            db (Session): Database session.
            door_id (int): ID of the door.

        Returns:
            bool | str: True if deletion was successful, else a reason string.
        """
        logger.info("Door deletion initiated: id=%d", door_id)
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning("Door deletion failed: door with id [%d] not found", door_id)
            return DoorManagementReason.DOOR_NOT_FOUND
        db.delete(door)
        db.commit()
        logger.info("Door deleted successfully: id=%d", door_id)
        return True
    
    @staticmethod
    def list_doors(db: Session, limit: int = 10, offset: int = 0) -> list[Door]:
        """
        List all doors in the database.

        Args:
            db (Session): Database session.
            limit (int): Maximum number of doors to return.
            offset (int): Number of doors to skip before starting to collect the result set.

        Returns:
            list[Door]: List of all doors.
        """
        logger.info("Listing all doors")
        # handle negative limit and offset
        limit = max(0, limit)
        offset = max(0, offset)
        doors = db.query(Door).offset(offset).limit(limit).all()
        logger.info("Total doors found: %d", len(doors))
        return doors