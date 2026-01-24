"""
Service layer for managing role-door mappings.
Provides business logic related to role-door associations.
"""

from sqlalchemy.orm import Session

from app.core.constants import (
    DoorManagementReason,
    RoleDoorMappingReason,
    RoleManagementReason,
)
from app.core.logging import get_logger
from app.models.door import Door
from app.models.role import Role
from app.models.role_door_access import RoleDoorAccess

logger = get_logger(__name__)


class RoleDoorMappingService:
    """Service class for managing role-door access mappings."""

    @staticmethod
    def assign_door_to_role(db: Session, role_id: int, door_id: int) -> str:
        """
        Assign a door to a role (grant role access to door).

        Args:
            db: Database session.
            role_id: ID of the role to grant access.
            door_id: ID of the door to grant access to.

        Returns:
            Reason string indicating result (MAPPING_GRANTED or error reason).
        """
        logger.info(
            "Assigning door to role initiated: role_id=%d, door_id=%d",
            role_id,
            door_id,
        )
        # check if role exists
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning(
                "Assignment failed: role with id [%d] not found", role_id
            )
            return RoleManagementReason.ROLE_NOT_FOUND
        # check if door exists
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning(
                "Assignment failed: door with id [%d] not found", door_id
            )
            return DoorManagementReason.DOOR_NOT_FOUND

        # check if mapping already exists
        existing_mapping = (
            db.query(RoleDoorAccess)
            .filter(
                RoleDoorAccess.role_id == role_id,
                RoleDoorAccess.door_id == door_id,
            )
            .first()
        )
        if existing_mapping:
            logger.warning(
                "Mapping creation failed: "
                "mapping for role_id [%d] and door_id [%d] already exists",
                role_id,
                door_id,
            )
            return RoleDoorMappingReason.MAPPING_ALREADY_EXISTS
        new_mapping = RoleDoorAccess(role_id=role_id, door_id=door_id)
        db.add(new_mapping)
        db.commit()
        logger.info(
            "Mapping created successfully: " "id=%d, role_id=%d, door_id=%d",
            new_mapping.id,
            role_id,
            door_id,
        )
        return RoleDoorMappingReason.MAPPING_GRANTED

    @staticmethod
    def revoke_door_from_role(db: Session, role_id: int, door_id: int) -> str:
        """
        Revoke a door from a role (deny role access to door).

        Args:
            db: Database session.
            role_id: ID of the role to revoke access from.
            door_id: ID of the door to revoke access from.

        Returns:
            Reason string indicating result (MAPPING_REVOKED or error reason).
        """
        logger.info(
            "Revoking door from role initiated:" " role_id=%d, door_id=%d",
            role_id,
            door_id,
        )

        # check if role exists
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning(
                "Revocation failed: role with id [%d] not found", role_id
            )
            return RoleManagementReason.ROLE_NOT_FOUND
        # check if door exists
        door = db.query(Door).filter(Door.id == door_id).first()
        if not door:
            logger.warning(
                "Revocation failed: door with id [%d] not found", door_id
            )
            return DoorManagementReason.DOOR_NOT_FOUND

        # check if mapping exists
        mapping = (
            db.query(RoleDoorAccess)
            .filter(
                RoleDoorAccess.role_id == role_id,
                RoleDoorAccess.door_id == door_id,
            )
            .first()
        )
        if mapping:
            db.delete(mapping)
            db.commit()
            logger.info(
                "Mapping revoked successfully: " "role_id=%d, door_id=%d",
                role_id,
                door_id,
            )
            return RoleDoorMappingReason.MAPPING_REVOKED
        logger.warning(
            "Revocation failed: "
            "mapping for role_id [%d] and door_id [%d] not found",
            role_id,
            door_id,
        )
        return RoleDoorMappingReason.MAPPING_NOT_FOUND

    @staticmethod
    def list_doors_for_role(db: Session, role_id: int) -> list[Door] | str:
        """
        List all door id assigned to a role.

        Args:
            db: Database session.
            role_id: ID of the role to get accessible doors for.

        Returns:
            List of door id mapped to the role, or ROLE_NOT_FOUND error reason string.
        """

        logger.info("Listing doors for role initiated: role_id=%d", role_id)

        # check if role exists
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning(
                "Listing failed: role with id [%d] not found", role_id
            )
            return RoleManagementReason.ROLE_NOT_FOUND

        mappings = (
            db.query(RoleDoorAccess)
            .filter(RoleDoorAccess.role_id == role_id)
            .all()
        )

        logger.info(
            "Listing doors for role completed: role_id=%d, "
            "number_of_doors=%d",
            role_id,
            len(mappings),
        )
        # getting door details
        door_id_list = [mapping.door_id for mapping in mappings]
        door_list = db.query(Door).filter(Door.id.in_(door_id_list)).all()
        return door_list
