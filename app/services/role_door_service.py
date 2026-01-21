"""
Service layer for managing role-door mappings.
Provides business logic related to role-door associations.
"""

from sqlalchemy.orm import Session
from app.models.role import Role
from app.models.door import Door
from app.models.role_door_access import RoleDoorAccess
from app.core.constants import (
    RoleDoorMappingReason,
    DoorManagementReason,
    RoleManagementReason
)
from app.core.logging import get_logger

logger = get_logger(__name__)

class RoleDoorMappingService:
    """Service class for managing role-door mappings."""
    @staticmethod
    def assign_door_to_role(db: Session, role_id: int, door_id:int):
        """
        Assign a door to a role.

        Args:
            db (Session): Database session.
            role_id (int): ID of the role.
            door_id (int): ID of the door.

        Returns:
            RoleDoorAccess | str: The created mapping or a reason string.
        """
        logger.info("Assigning door to role initiated: role_id=%d, door_id=%d",
                    role_id, door_id)
        # check if role exists
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning("Assignment failed: role with id [%d] not found",
                           role_id)
            return RoleManagementReason.ROLE_NOT_FOUND
        # check if door exists
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning("Assignment failed: door with id [%d] not found",
                           door_id)
            return DoorManagementReason.DOOR_NOT_FOUND
        
        # check if mapping already exists
        existing_mapping = db.query(RoleDoorAccess).filter(
            RoleDoorAccess.role_id == role_id,
            RoleDoorAccess.door_id == door_id
        ).first()
        if existing_mapping:
            logger.warning(
                "Mapping creation failed: "
                "mapping for role_id [%d] and door_id [%d] already exists",
                role_id, door_id)
            return RoleDoorMappingReason.MAPPING_ALREADY_EXISTS
        new_mapping = RoleDoorAccess(
            role_id=role_id,
            door_id=door_id
        )
        db.add(new_mapping)
        db.commit()
        logger.info("Mapping created successfully: "
                    "id=%d, role_id=%d, door_id=%d",
                    new_mapping.id, role_id, door_id)
        return RoleDoorMappingReason.MAPPING_GRANTED
    
    @staticmethod
    def revoke_door_from_role(db: Session, role_id: int, door_id:int):
        """
        Revoke a door from a role.
        
        Args:
            db (Session): Database session.
            role_id (int): ID of the role.
            door_id (int): ID of the door.
        Returns:
            str: Reason string indicating the result.
        """
        logger.info("Revoking door from role initiated:"
                    " role_id=%d, door_id=%d", role_id, door_id)
        
        # check if role exists
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning("Revocation failed: role with id [%d] not found",
                           role_id)
            return RoleManagementReason.ROLE_NOT_FOUND
        # check if door exists
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning("Revocation failed: door with id [%d] not found",
                           door_id)
            return DoorManagementReason.DOOR_NOT_FOUND
        
        # check if mapping exists        
        mapping = db.query(RoleDoorAccess).filter(
            RoleDoorAccess.role_id == role_id,
            RoleDoorAccess.door_id == door_id
        ).first()
        if mapping:
            db.delete(mapping)
            db.commit()
            logger.info("Mapping revoked successfully: "
                        "role_id=%d, door_id=%d", role_id, door_id)
            return RoleDoorMappingReason.MAPPING_REVOKED
        logger.warning("Revocation failed: "
                       "mapping for role_id [%d] and door_id [%d] not found",
                       role_id, door_id)
        return RoleDoorMappingReason.MAPPING_NOT_FOUND

    @staticmethod
    def list_doors_for_role(db: Session, role_id: int):
        """
        List all doors assigned to a role.
        
        Args:
            db (Session): Database session.
            role_id (int): ID of the role.
        Returns:
            list[Door] | str: List of doors or a reason string.
        """
        
        logger.info("Listing doors for role initiated: role_id=%d", role_id)
        
        # check if role exists
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning("Listing failed: role with id [%d] not found",
                           role_id)
            return RoleManagementReason.ROLE_NOT_FOUND
        
        mappings = db.query(RoleDoorAccess).filter(
            RoleDoorAccess.role_id == role_id
        ).all()
        
        logger.info("Listing doors for role completed: role_id=%d, "
                    "number_of_doors=%d",
                    role_id, len(mappings))
        return mappings