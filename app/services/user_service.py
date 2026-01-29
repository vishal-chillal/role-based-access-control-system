"""
Service layer for user management.
Handles business logic related to users.
"""

from sqlalchemy.orm import Session

from app.core.constants import (
    RoleManagementReason,
    UserManagementReason,
    UserStatus,
)
from app.core.logging import get_logger
from app.models.role import Role
from app.models.user import User

logger = get_logger(__name__)


class UserService:
    """Service class for user management."""

    @staticmethod
    def create_user(
        db: Session, name: str, email: str, role_id: int, status: str
    ) -> User | str:
        """
        Create a new user in the database.

        Args:
            db (Session): Database session.
            name: (str): Name for creating user
            email: (str): email for creating user
            role_id: (int): role_id for creating user
            status: (str): Status for creating user

        Returns:
            User | str: The created user or a reason string.
        """
        logger.info("User creation initiated: name=%s, email=%s", name, email)
        existing_user = db.query(User).filter(User.name == name).first()
        if existing_user:
            return UserManagementReason.USER_ALREADY_EXISTS

        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            return RoleManagementReason.ROLE_NOT_FOUND

        if status not in UserStatus:
            return UserManagementReason.INVALID_STATUS

        new_user = User(name=name, email=email, role_id=role_id, status=status)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        logger.info(
            "User created successfully: id=%d, name=%s",
            new_user.id,
            new_user.name,
        )
        return new_user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User | str:
        """
        Retrieve a user by their ID.

        Args:
            db (Session): Database session.
            user_id (int): ID of the user.

        Returns:
            User | str: The user if found, else a reason string.
        """
        logger.info("User retrieval initiated: id=%d", user_id)
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.warning(
                "User retrieval failed: user with id [%d] not found", user_id
            )
            return UserManagementReason.USER_NOT_FOUND
        logger.info(
            "User retrieved successfully: id=%d, name=%s", user.id, user.name
        )
        return user

    @staticmethod
    def list_users(db: Session, limit: int = 10, offset: int = 0) -> list[User]:
        """
        List all users in the database.

        Args:
            db (Session): Database session.
            limit (int): Maximum number of users to return.
            offset (int): Number of users to skip.
        Returns:
            list[User]: List of all users.
        """
        logger.info("Listing all users")

        limit = max(0, limit)
        offset = max(0, offset)
        logger.info("Fetching users with limit=%d and offset=%d", limit, offset)
        users = db.query(User).limit(limit).offset(offset).all()
        logger.info("Total users found: %d", len(users))
        return users

    @staticmethod
    def delete_user(db: Session, user_id: int) -> User | str:
        """
        Delete a user by their ID.

        Args:
            db (Session): Database session.
            user_id (int): ID of the user to delete.

        Returns:
            User | str: User if deletion was successful, else a reason string.
        """
        logger.info("User deletion initiated: id=%d", user_id)
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.warning(
                "User deletion failed: user with id [%d] not found", user_id
            )
            return UserManagementReason.USER_NOT_FOUND
        if user.status == UserStatus.TERMINATED:
            logger.warning(
                "User deletion failed: user with id [%d] is already terminated",
                user_id,
            )
            return UserManagementReason.INVALID_STATUS
        user.status = UserStatus.TERMINATED
        db.commit()
        db.refresh(user)
        logger.info(
            "User deleted (terminated) successfully:id=%d, name=%s",
            user.id,
            user.name,
        )
        return user

    @staticmethod
    def update_user_status(
        db: Session, user_id: int, status_data: str
    ) -> User | str:
        """
        Update the active status of a user.
        Args:
            db (Session): Database session.
            user_id (int): ID of the user to update.
            status_data (UserUpdateStatus): New status data.
        Returns:
            User | str: The updated user or a reason string.
        """
        logger.info(
            "User status update initiated: id=%d, new_status=%s",
            user_id,
            status_data,
        )

        # status should not be set to terminated, only delete flow will set user status to terminated
        if (
            status_data not in UserStatus
            or status_data == UserStatus.TERMINATED
        ):
            return UserManagementReason.INVALID_STATUS
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return UserManagementReason.USER_NOT_FOUND

        # Prevent changing status if user is terminated
        if user.status == UserStatus.TERMINATED:
            return UserManagementReason.INVALID_STATUS

        user.status = status_data
        db.commit()
        db.refresh(user)
        logger.info(
            "User status updated successfully: id=%d, new_status=%s",
            user.id,
            user.status,
        )
        return user
