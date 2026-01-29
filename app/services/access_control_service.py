"""
Access Control Service Module.

This module provides functionalities to manage access control
for office doors based on user roles.
Contains core RBAC logic and access verification methods.
"""

from sqlalchemy.orm import Session

from app.core.constants import AccessDecisionReason, UserStatus
from app.core.logging import get_logger
from app.models.access_card import AccessCard
from app.models.role_door_access import RoleDoorAccess
from app.models.user import User

logger = get_logger(__name__)


class AccessControlService:
    """Service to manage access control based on user roles."""

    @staticmethod
    def check_access(
        db: Session, card_uid: str, door_id: int
    ) -> tuple[bool, str]:
        """
        Check if the access card has permission to access the specified door.

        Args:
            db (Session): Database session.
            card_uid (str): UID of the access card.
            door_id (int): ID of the door to access.
        Returns:
            tuple[bool, str]: Access granted status and message.
        """
        logger.info(
            "Access check initiated: card_uid=%s, door_id=%s", card_uid, door_id
        )

        card = (
            db.query(AccessCard).filter(AccessCard.card_uid == card_uid).first()
        )
        if not card or not card.is_active:
            logger.warning(
                "Access denied: invalid or inactive card [%s]", card_uid
            )
            return False, AccessDecisionReason.INVALID_OR_INACTIVE_CARD
        user = db.query(User).filter(User.id == card.user_id).first()
        if not user or not user.status == UserStatus.ACTIVE:
            logger.warning(
                "Access denied: user inactive for card [%s]", card_uid
            )
            return False, AccessDecisionReason.INACTIVE_USER

        role_access = (
            db.query(RoleDoorAccess)
            .filter(
                RoleDoorAccess.role_id == user.role_id,
                RoleDoorAccess.door_id == door_id,
            )
            .first()
        )

        if not role_access:
            logger.warning(
                "Access denied: role has no access for role [%s] and door [%s]",
                user.role_id,
                door_id,
            )
            return False, AccessDecisionReason.ROLE_HAS_NO_ACCESS

        logger.info(
            "Access granted: card_uid=%s, door_id=%s", card_uid, door_id
        )
        return True, AccessDecisionReason.ACCESS_GRANTED
