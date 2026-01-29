"""
Unit tests for access card service.
- create access card with valid user id
- update access card state
- get access card by ID
- delete access card

- create access card with invalid user
- create duplicate access card
- get non-existent access card
- delete non-existent access card
- update access card with invalid user state
- update status of non-existent access card
- update status of access card with invalid user

"""

import pytest
from assertpy import assert_that
from sqlalchemy.orm import Session

from app.core.constants import (
    AccessCardManagementReason,
    UserManagementReason,
    UserStatus,
)
from app.models.access_card import AccessCard
from app.models.user import User
from app.services.access_card_service import AccessCardService
from app.services.user_service import UserService
from tests.factories.access_card_factory import build_access_card_payload


def helper_validate_function(response, user_id: int, is_active: bool = True):
    """
    Helper function to validate the responcse, comparing with access card data
    """
    assert_that(response).described_as(
        "Response access card shoul be of type AccessCard"
    ).is_type_of(AccessCard)
    assert_that(user_id).described_as("Email should match").is_equal_to(
        response.user_id
    )
    assert_that(response.is_active).described_as(
        "is_active state should match"
    ).is_equal_to(is_active)


# ------------------ Positive tests ---------------------- #


def test_create_access_card_with_valid_user(access_card_factory):
    """Test creating a access card with a valid role."""
    # setup
    access_cards, user_id = access_card_factory(cards=1, prefix="test_create_")
    # validation
    card_resp = access_cards[0]
    helper_validate_function(response=card_resp, user_id=user_id)


def test_update_access_card_status(db_session: Session, access_card_factory):
    """Update status of the access card"""
    # setup
    access_cards, user_id = access_card_factory(cards=1, prefix="test_update_")
    # validation
    card_resp = access_cards[0]
    helper_validate_function(response=card_resp, user_id=user_id)

    # update access card status
    update_access_card_resp = AccessCardService.update_access_card_state(
        db=db_session, access_card_id=card_resp.id, state_data=False
    )
    helper_validate_function(
        response=update_access_card_resp, user_id=user_id, is_active=False
    )


def test_get_access_card_by_id(db_session: Session, access_card_factory):
    """Test retrieving a access card by ID."""
    # setup
    access_cards, user_id = access_card_factory(cards=1, prefix="test_get_")
    # validation
    card_resp = access_cards[0]
    helper_validate_function(response=card_resp, user_id=user_id)

    # Retrieve the access card by ID
    retrieved_access_card = AccessCardService.get_access_card_by_id(
        db=db_session, access_card_id=card_resp.id
    )

    # Validate response
    helper_validate_function(
        response=card_resp,
        user_id=retrieved_access_card.user_id,
        is_active=retrieved_access_card.is_active,
    )


def test_delete_access_card(db_session: Session, access_card_factory):
    """Test delete access card by its it"""
    # setup
    access_cards, user_id = access_card_factory(cards=1, prefix="test_delete_")

    # validation
    card_resp = access_cards[0]
    helper_validate_function(response=card_resp, user_id=user_id)

    # Delete access card
    AccessCardService.delete_access_card(
        db=db_session, access_card_id=card_resp.id
    )

    # Retrieve the access card by ID
    retrieved_access_card = AccessCardService.get_access_card_by_id(
        db=db_session, access_card_id=card_resp.id
    )

    assert_that(AccessCardManagementReason.CARD_NOT_FOUND).described_as(
        "Get card by id should give error after card deletion"
    ).is_equal_to(retrieved_access_card)


def test_list_access_cards(db_session: Session, access_card_factory):
    """Test listing of access cards"""
    # get old access cards
    response = AccessCardService.list_access_cards(db=db_session)
    old_access_card_count = len(response)
    # setup
    access_cards, user_id = access_card_factory(cards=2, prefix="test_create_")

    # validation
    card_resp = access_cards[0]
    helper_validate_function(response=card_resp, user_id=user_id)

    # listing of access cards
    response = AccessCardService.list_access_cards(db=db_session, limit=20)
    assert_that(len(response)).described_as(
        f"Total access cards listed should be {2 + old_access_card_count}"
    ).is_equal_to(2 + old_access_card_count)


# ------------------------ Negative Tests ------------------------------ #


def test_create_access_card_with_invalid_user(access_card_factory):
    """Test creating a access card with an invalid user."""
    invalid_user_id = 9999  # Assuming this user ID does not exist

    result, _ = access_card_factory(
        cards=1, prefix="test_invalid_user_id_", user_id=invalid_user_id
    )
    assert_that(result[0]).described_as(
        "Result should be User Not Found"
    ).is_equal_to(UserManagementReason.USER_NOT_FOUND)


def test_create_duplicate_access_card(db_session: Session, access_card_factory):
    """Test creating a duplicate access card (same card UID)."""
    # Create access card
    access_cards, user_id = access_card_factory(
        cards=1, prefix="test_duplicate_uid_"
    )
    card_data = access_cards[0]
    # validate
    helper_validate_function(response=card_data, user_id=user_id)

    result = AccessCardService.create_access_card(
        db=db_session,
        card_uid=card_data.card_uid,
        user_id=card_data.user_id,
        is_active=card_data.is_active,
    )
    assert_that(result).described_as(
        "Result should be  CARD_ALREADY_EXISTS"
    ).is_equal_to(AccessCardManagementReason.CARD_ALREADY_EXISTS)


def test_invalid_user_status(db_session: Session, user_factory):
    """
    Test card creation with invalid status of the user (Inactive or tetminited)
    """
    # Create user
    prefix = "test_invalid_user_state_"
    users = user_factory(users=1, prefix=prefix)

    assert_that(users[0]).described_as(
        "Response user should not be None"
    ).is_type_of(User)

    # update user status
    user = UserService.update_user_status(
        db=db_session, user_id=users[0].id, status_data=UserStatus.INACTIVE
    )
    assert_that(user).described_as(
        "Response user should not be None"
    ).is_type_of(User)
    assert_that(UserStatus.INACTIVE).described_as(
        "USer status should be terminated"
    ).is_equal_to(user.status)

    # create card payload and then create access card
    card_data = build_access_card_payload(prefix=prefix, user_id=users[0].id)
    result = AccessCardService.create_access_card(
        db=db_session,
        card_uid=card_data["card_uid"],
        user_id=card_data["user_id"],
        is_active=card_data["is_active"],
    )

    assert_that(result).described_as(
        "Result should be Invalid status"
    ).is_equal_to(UserManagementReason.INVALID_STATUS)


def test_activate_card_with_inactive_users(
    db_session: Session, access_card_factory
):
    """
    Test card creation/updation with
    invalid status of the user (Inactive or tetminited)
    """
    # Create user
    prefix = "test_invalid_user_state_"
    cards, user_id = access_card_factory(cards=1, prefix=prefix)

    helper_validate_function(response=cards[0], user_id=user_id)

    # update user status
    user = UserService.update_user_status(
        db=db_session, user_id=user_id, status_data=UserStatus.INACTIVE
    )

    assert_that(user).described_as(
        "Response user should not be None"
    ).is_type_of(User)
    assert_that(UserStatus.INACTIVE).described_as(
        "USer status should be inactive"
    ).is_equal_to(user.status)

    # update is_active state of the card after deactivating user
    result = AccessCardService.update_access_card_state(
        db=db_session, access_card_id=cards[0].id, state_data=False
    )
    helper_validate_function(response=result, user_id=user_id, is_active=False)

    # reactive the card, should fail because user is Inactive
    result = AccessCardService.update_access_card_state(
        db=db_session, access_card_id=cards[0].id, state_data=True
    )

    assert_that(result).described_as(
        "Result should be Invalid status"
    ).is_equal_to(UserManagementReason.INVALID_STATUS)

    # update card status of terminated user
    UserService.delete_user(db=db_session, user_id=user_id)
    assert_that(user).described_as(
        "Response user should not be None"
    ).is_type_of(User)
    assert_that(UserStatus.TERMINATED).described_as(
        "USer status should be inactive"
    ).is_equal_to(user.status)

    # update is_active state of the card after deactivating user
    result = AccessCardService.update_access_card_state(
        db=db_session, access_card_id=cards[0].id, state_data=True
    )

    assert_that(result).described_as(
        "Result should be Invalid status"
    ).is_equal_to(UserManagementReason.INVALID_STATUS)


@pytest.mark.parametrize("data", ["DELETE", "GET", "UPDATE"])
def test_nonexistant_access_card(db_session: Session, data):
    """Test deletion of invalid access card"""
    non_existent_access_card_id = 9999

    if data == "DELETE":
        result = AccessCardService.delete_access_card(
            db=db_session, access_card_id=non_existent_access_card_id
        )
    elif data == "GET":
        result = AccessCardService.get_access_card_by_id(
            db=db_session, access_card_id=non_existent_access_card_id
        )

    elif data == "UPDATE":
        result = AccessCardService.update_access_card_state(
            db=db_session,
            access_card_id=non_existent_access_card_id,
            state_data=False,
        )

    assert_that(result).described_as(
        "Result should be ACCESS CARD_NOT_FOUND"
    ).is_equal_to(AccessCardManagementReason.CARD_NOT_FOUND)
