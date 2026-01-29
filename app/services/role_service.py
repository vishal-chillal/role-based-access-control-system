"""
Service layer for role management.
Provides business logic related to roles.
"""

from sqlalchemy.orm import Session

from app.core.constants import RoleManagementReason
from app.core.logging import get_logger
from app.models.role import Role
from app.models.role_door_access import RoleDoorAccess
from app.models.user import User

logger = get_logger(__name__)


class RoleService:
    """Service class for managing roles."""

    @staticmethod
    def create_role(
        db: Session, name: str, description: str | None
    ) -> Role | str:
        """
        Create a new role in the database.

        Args:
            db: Database session.
            name: Unique name of the role.
            description: Optional description of the role's purpose.

        Returns:
            The created Role instance, or ROLE_ALREADY_EXISTS error reason string.
        """
        logger.info("Role creation initiated: name=%s", name)
        existing_role = db.query(Role).filter(Role.name == name).first()
        if existing_role:
            logger.warning(
                "Role creation failed: role with name [%s] already exists", name
            )
            return RoleManagementReason.ROLE_ALREADY_EXISTS
        new_role = Role(name=name, description=description)
        db.add(new_role)
        db.commit()
        db.refresh(new_role)
        logger.info(
            "Role created successfully: id=%d, name=%s",
            new_role.id,
            new_role.name,
        )
        return new_role

    @staticmethod
    def get_role_by_id(db: Session, role_id: int) -> Role | str:
        """
        Retrieve a role by its ID.

        Args:
            db: Database session.
            role_id: ID of the role to retrieve.

        Returns:
            The Role instance if found, or ROLE_NOT_FOUND error reason string.
        """
        logger.info("Role retrieval initiated: id=%d", role_id)
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning(
                "Role retrieval failed: role with id [%d] not found", role_id
            )
            return RoleManagementReason.ROLE_NOT_FOUND
        logger.info(
            "Role retrieved successfully: id=%d, name=%s", role.id, role.name
        )
        return role

    @staticmethod
    def delete_role(db: Session, role_id: int) -> bool | str:
        """
        Delete a role by its ID.

        Args:
            db: Database session.
            role_id: ID of the role to delete.

        Returns:
            True if deletion was successful, or ROLE_NOT_FOUND error reason string.
        """
        logger.info("Role deletion initiated: id=%d", role_id)
        role = db.query(Role).filter(Role.id == role_id).first()
        if role:
            # check if role is currently being used by any user
            users = db.query(User).filter(User.role_id == role_id).all()
            if users:
                logger.warning(
                    "Role deletion failed: role with id [%d],", role_id
                )
                logger.warning(
                    "Role is being used by [%d] users, can not delete the role",
                    len(users),
                )
                return RoleManagementReason.ROLE_IS_BEING_USED

            # if role is linked to a door, delete that entry
            db.query(RoleDoorAccess).filter(
                RoleDoorAccess.role_id == role_id
            ).delete(synchronize_session=False)
            db.commit()

            db.delete(role)
            db.commit()
            logger.info(
                "Role deleted successfully: id=%d, name=%s", role.id, role.name
            )
            return True
        logger.warning(
            "Role deletion failed: role with id [%d] not found", role_id
        )
        return RoleManagementReason.ROLE_NOT_FOUND

    @staticmethod
    def list_roles(db: Session, limit: int = 10, offset: int = 0) -> list[Role]:
        """
        List all roles in the database with pagination.

        Args:
            db: Database session.
            limit: Maximum number of roles to return (default: 10).
            offset: Number of roles to skip for pagination (default: 0).

        Returns:
            List of Role instances, paginated according to limit and offset.
        """
        logger.info("Listing all roles")
        # handle negative limit and offset
        limit = max(0, limit)
        offset = max(0, offset)
        roles = db.query(Role).offset(offset).limit(limit).all()
        logger.info("Total roles found: %d", len(roles))
        return roles
