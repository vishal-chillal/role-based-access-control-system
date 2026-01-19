"""
Service layer for role management.
Provides business logic related to roles.
"""

from sqlalchemy.orm import Session
from app.models.role import Role
from app.core.constants import RoleManagementReason
from app.core.logging import get_logger

logger = get_logger(__name__)

class RoleService:
    """Service class for managing roles."""

    @staticmethod
    def create_role(db: Session, name: str, description: str | None):
        """
        Create a new role in the database.

        Args:
            db (Session): Database session.
            name (str): Name of the role.
            description (str, optional): Description of the role.

        """
        logger.info("Role creation initiated: name=%s", name)
        existing_role = db.query(Role).filter(Role.name == name).first()
        if existing_role:
            logger.warning("Role creation failed: role with name [%s] already exists", name)
            return RoleManagementReason.ROLE_ALREADY_EXISTS
        new_role = Role(
            name=name,
            description=description
        )
        db.add(new_role)
        db.commit()
        db.refresh(new_role)
        logger.info("Role created successfully: id=%d, name=%s", new_role.id, new_role.name)
        return new_role
    
    @staticmethod
    def get_role_by_id(db: Session, role_id: int) -> Role | str:
        """
        Retrieve a role by its ID.

        Args:
            db (Session): Database session.
            role_id (int): ID of the role.

        Returns:
            Role | str: The role if found, else a reason string.
        """
        logger.info("Role retrieval initiated: id=%d", role_id)
        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            logger.warning("Role retrieval failed: role with id [%d] not found", role_id)
            return RoleManagementReason.ROLE_NOT_FOUND
        logger.info("Role retrieved successfully: id=%d, name=%s", role.id, role.name)
        return role
    
    @staticmethod
    def delete_role(db: Session, role_id: int) -> bool | str:
        """
        Delete a role by its ID.

        Args:
            db (Session): Database session.
            role_id (int): ID of the role to delete.

        Returns:
            bool | str: True if deletion was successful, else a reason string.
        """
        logger.info("Role deletion initiated: id=%d", role_id)
        role = db.query(Role).filter(Role.id == role_id).first()
        if role:
            db.delete(role)
            db.commit()
            logger.info("Role deleted successfully: id=%d, name=%s", role.id, role.name)
            return True
        logger.warning("Role deletion failed: role with id [%d] not found", role_id)
        return RoleManagementReason.ROLE_NOT_FOUND
    
    
    @staticmethod
    def list_roles(db: Session, limit: int = 10, offset: int = 0) -> list[Role]:
        """
        List all roles in the database.

        Args:
            db (Session): Database session.
            limit (int): Maximum number of roles to return.
            offset (int): Number of roles to skip before starting to collect the result set.
        Returns:
            list[Role]: List of all roles.
        """
        logger.info("Listing all roles")
        # handle negative limit and offset
        limit = max(0, limit)
        offset = max(0, offset)
        roles = db.query(Role).offset(offset).limit(limit).all()
        logger.info("Total roles found: %d", len(roles))
        return roles
