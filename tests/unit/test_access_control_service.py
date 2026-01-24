"""
Unit tests for the Access Control Service.

Tests the core access control logic that determines whether a user can
access a specific door based on:
- Card validity and active status
- User active status
- Role-to-door access mappings

Test Coverage:
    - Access granted when all conditions are met
    - Access denied for invalid or inactive cards
    - Access denied for inactive users
    - Access denied when role has no door access
"""

from assertpy import assert_that
from sqlalchemy.orm import Session

from app.core.constants import AccessDecisionReason
from app.models.access_card import AccessCard
from app.models.door import Door
from app.models.role import Role
from app.models.role_door_access import RoleDoorAccess
from app.models.user import User
from app.services.access_control_service import AccessControlService


def setup_valid_access(db: Session) -> tuple[str, int]:
    """
    Setup a valid access scenario with all required mappings.

    Creates a complete setup with:
    - A role (Admin)
    - A door (Server Room)
    - A user with the role
    - An active access card for the user
    - A mapping granting the role access to the door

    Args:
        db: SQLAlchemy database session.

    Returns:
        tuple: (card_uid, door_id) for accessing check_access method.
    """
    role = Role(name="Admin", description="Administrator with full access")
    db.add(role)
    db.flush()

    door = Door(name="Server Room", floor=1, is_restricted=True)
    db.add(door)
    db.flush()

    user = User(
        name="johndoe",
        email="johndoe@example.com",
        status="active",
        role_id=role.id,
    )
    db.add(user)
    db.flush()

    card = AccessCard(
        card_uid="valid-card-uid-123", user_id=user.id, is_active=True
    )
    db.add(card)
    db.flush()

    role_door_access = RoleDoorAccess(role_id=role.id, door_id=door.id)
    db.add(role_door_access)

    db.commit()
    return card.card_uid, door.id


def test_access_granted(db_session: Session):
    """
    Test access granted for valid card, active user, and valid mapping.

    Verifies that access is granted when:
    - Card exists and is active
    - User is active
    - Role has access to the door

    Expected:
        - access_granted: True
        - reason: ACCESS_GRANTED
    """
    card_uid, door_id = setup_valid_access(db_session)
    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid=card_uid, door_id=door_id
    )

    assert_that(access_granted).described_as(
        "Access should be granted for valid card and door"
    ).is_true()
    assert_that(reason).described_as(
        "Reason should be ACCESS_GRANTED"
    ).is_equal_to(AccessDecisionReason.ACCESS_GRANTED)


def test_invalid_card(db_session: Session):
    """
    Test access denied for non-existent card UID.

    Verifies that access is denied when using a card UID that doesn't exist
    in the system.

    Expected:
        - access_granted: False
        - reason: INVALID_OR_INACTIVE_CARD
    """
    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid="invalid-card-uid", door_id=1
    )

    assert_that(access_granted).described_as(
        "Access should be denied for invalid card"
    ).is_false()
    assert_that(reason).described_as(
        "Reason should be INVALID_OR_INACTIVE_CARD"
    ).is_equal_to(AccessDecisionReason.INVALID_OR_INACTIVE_CARD)


def test_inactive_user(db_session: Session):
    """
    Test access denied when user is inactive or terminated.

    Verifies that access is denied even with a valid card if the user's
    status is not active (e.g., terminated).

    Expected:
        - access_granted: False
        - reason: INACTIVE_USER
    """
    role = Role(
        name="Employee", description="Regular employee with basic access"
    )
    db_session.add(role)
    db_session.flush()

    user = User(
        name="janedoe",
        email="janedoe@example.com",
        status="terminated",
        role_id=role.id,
    )
    db_session.add(user)
    db_session.flush()

    card = AccessCard(
        card_uid="inactive-user-card-456", user_id=user.id, is_active=True
    )
    db_session.add(card)
    db_session.flush()

    door = Door(name="Main Entrance", floor=1)
    db_session.add(door)
    db_session.flush()

    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid=card.card_uid, door_id=door.id
    )

    assert_that(access_granted).described_as(
        "Access should be denied for inactive user"
    ).is_false()
    assert_that(reason).described_as(
        "Reason should be INACTIVE_USER"
    ).is_equal_to(AccessDecisionReason.INACTIVE_USER)


def test_role_has_no_access(db_session: Session):
    """
    Test access denied when role lacks door access mapping.

    Verifies that access is denied when the user's role is not mapped
    to the requested door, regardless of card and user status.

    Expected:
        - access_granted: False
        - reason: ROLE_HAS_NO_ACCESS
    """
    role = Role(name="Intern", description="Intern with minimal access")
    db_session.add(role)
    db_session.flush()

    user = User(
        name="bobsmith",
        email="bobsmith@example.com",
        status="active",
        role_id=role.id,
    )
    db_session.add(user)
    db_session.flush()

    card = AccessCard(
        card_uid="no-access-card-789", user_id=user.id, is_active=True
    )
    db_session.add(card)
    db_session.flush()

    door = Door(name="Finance Room", floor=2, is_restricted=True)
    db_session.add(door)
    db_session.flush()

    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid=card.card_uid, door_id=door.id
    )

    assert_that(access_granted).described_as(
        "Access should be denied for role with no access"
    ).is_false()
    assert_that(reason).described_as(
        "Reason should be ROLE_HAS_NO_ACCESS"
    ).is_equal_to(AccessDecisionReason.ROLE_HAS_NO_ACCESS)
