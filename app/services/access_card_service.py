"""
Service layer for access card management
Handles business logic related to access cards.
"""

from sqlalchemy.orm import Session
from app.models.access_card import AccessCard
from app.models.user import User
from app.core.constants import (
    AccessCardManagementReason,
    UserManagementReason,
    UserStatus
)
from app.core.logging import get_logger

logger = get_logger(__name__)

class AccessCardService:
    """Service class for access card management."""

    @staticmethod
    def create_access_card(db: Session, card_uid: str,
                          user_id: int, is_active: bool) -> AccessCard | str:
        """
        Create a new access card in the database.

        Args:
            db (Session): Database session.
            card_uid (str): Unique string for creating access card.
            user_id (int): User id for creating access card.
            is_active (bool): Boolean flag for status of access card. 

        Returns:
            AccessCard | str: The created access card or a reason string.
        """
        logger.info("AccessCard creation initiated: user_id=%s, card_uid=%s",
                user_id, card_uid)
        existing_access_card = db.query(AccessCard).filter(
            AccessCard.card_uid == card_uid).first()
        if existing_access_card:
            return AccessCardManagementReason.CARD_ALREADY_EXISTS
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return UserManagementReason.USER_NOT_FOUND

        # access card assignment to a terminated/inactive user is not allowed
        if user.status in (UserStatus.TERMINATED, UserStatus.INACTIVE):
            return UserManagementReason.INVALID_STATUS
                
        new_access_card = AccessCard(
            card_uid=card_uid,
            user_id=user_id,
            is_active=is_active
        )
        db.add(new_access_card)
        db.commit()
        db.refresh(new_access_card)
        logger.info("Access card created successfully: id=%d for user id=%s",
                    new_access_card.id, new_access_card.user_id)
        return new_access_card
    
    @staticmethod
    def get_access_card_by_id(
        db: Session, access_card_id: int) -> AccessCard | str:
        """
        Retrieve an access card by their ID.

        Args:
            db (Session): Database session.
            access_card_id (int): ID of the access_card.

        Returns:
            AccessCard | str: The access card if found, else a reason string.
        """
        logger.info("Access card retrieval initiated: id=%d", access_card_id)
        access_card = db.query(
            AccessCard).filter(AccessCard.id == access_card_id).first()
        if not access_card:
            logger.warning(
                "Access card retrieval failed:"
"access card with id [%d] not found", access_card_id)
            return AccessCardManagementReason.ACCESSCARD_NOT_FOUND
        logger.info("Access Card retrieved successfully: id=%d, user_id=%d",
                    access_card.id, access_card.user_id)
        return access_card
    
    @staticmethod
    def list_access_cards(
        db: Session, limit: int = 10, offset: int = 0) -> list[AccessCard]:
        """
        List all access cards in the database.

        Args:
            db (Session): Database session.
            limit (int): Maximum number of access cards to return.
            offset (int): Number of access cards to skip.
        Returns:
            list[AccessCard]: List of all access cards.
        """
        logger.info("Listing all access cards")
        
        limit = max(0, limit)
        offset = max(0, offset)
        logger.info("Fetching access cards with limit=%d and offset=%d",
                    limit, offset)
        access_cards = db.query(AccessCard).limit(limit).offset(offset).all()
        logger.info("Total access cards found: %d", len(access_cards))
        return access_cards
    
    @staticmethod
    def delete_access_card(db: Session, access_card_id: int) -> bool | str:
        """
        Delete an access card by their ID.

        Args:
            db (Session): Database session.
            access_card_id (int): ID of the access card to delete.

        Returns:
            bool | str: True if deletion was successful, else a reason string.
        """
        logger.info("Access card deletion initiated: id=%d", access_card_id)
        access_card = db.query(AccessCard).filter(
            AccessCard.id == access_card_id).first()
        if not access_card:
            logger.warning(
                "Access card deletion failed: Card with id [%d] not found",
                access_card_id)
            return AccessCardManagementReason.ACCESSCARD_NOT_FOUND
        db.delete(access_card)
        db.commit()
        logger.info(
            "Access card :id=%d for user id:user_id=%s deleted successfully",
            access_card.id, access_card.user_id)
        return True
        
    
    @staticmethod
    def update_access_card_state(db: Session,
                           access_card_id: int,
                           state_data) -> AccessCard | str:
        """
        Update the active state of an access card.
        Args:
            db (Session): Database session.
            access_card_id (int): ID of the access card to update.
            state_data (bool): New state of access card.
        Returns:
            AccessCard | str: The updated access card or a reason string.
        """
        logger.info("Access card state update initiated: id=%d, new_status=%s",
                    access_card_id, state_data)
        
        access_card = db.query(AccessCard).filter(
            AccessCard.id == access_card_id).first()
        if not access_card:
            return AccessCardManagementReason.ACCESSCARD_NOT_FOUND
        
        if state_data == True:
            # get user details, chech if user status is active or not
            user = db.query(User).filter(User.id == access_card.user_id).first()

            if not user:
                return UserManagementReason.USER_NOT_FOUND
            
            # Card activation of a terminated/inactive user is not allowed
            if user.status in (UserStatus.TERMINATED, UserStatus.INACTIVE):
                return UserManagementReason.INVALID_STATUS
                    
        access_card.is_active = state_data
        db.commit()
        db.refresh(access_card)
        logger.info(
            "Access card state updated successfully: id=%d, new_state=%s",
            access_card.id, access_card.is_active)
        return access_card