"""
Unit tests for the Access Control Service.
- Testing access granted and denied scenarios.
- Testing various reasons for access denial.
"""
from assertpy import assert_that

from app.services.access_control_service import AccessControlService
from app.core.constants import AccessDecisionReason
from app.models.role_door_access import RoleDoorAccess
from app.models.access_card import AccessCard
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.role import Role
from app.models.door import Door


def setup_valid_access(db: Session) -> tuple[str, int]:
    """Setup valid access scenario and return card UID and door ID."""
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
        role_id=role.id)
    db.add(user)
    db.flush()

    card = AccessCard(card_uid="valid-card-uid-123", user_id=user.id, is_active=True)
    db.add(card)
    db.flush()

    role_door_access = RoleDoorAccess(role_id=role.id, door_id=door.id)
    db.add(role_door_access)
    
    db.commit()
    return card.card_uid, door.id


def test_access_granted(db_session: Session):
    """Test access granted scenario."""
    card_uid, door_id = setup_valid_access(db_session)
    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid=card_uid, door_id=door_id)

    assert_that(access_granted).described_as(
        "Access should be granted for valid card and door").is_true()
    assert_that(reason).described_as(
        "Reason should be ACCESS_GRANTED").is_equal_to(
            AccessDecisionReason.ACCESS_GRANTED)


def test_invalid_card(db_session: Session):
    """Test invalid card scenario."""
    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid="invalid-card-uid", door_id=1)

    assert_that(access_granted).described_as(
        "Access should be denied for invalid card").is_false()
    assert_that(reason).described_as(
        "Reason should be INVALID_OR_INACTIVE_CARD").is_equal_to(
            AccessDecisionReason.INVALID_OR_INACTIVE_CARD)

def test_inactive_user(db_session: Session):
    """Test inactive user scenario."""
    role = Role(name="Employee", description="Regular employee with basic access")
    db_session.add(role)
    db_session.flush()


    user = User(
        name="janedoe",
        email="janedoe@example.com",
        status="terminated",
        role_id=role.id)
    db_session.add(user)
    db_session.flush()

    card = AccessCard(card_uid="inactive-user-card-456", user_id=user.id, is_active=True)
    db_session.add(card)
    db_session.flush()

    door = Door(name="Main Entrance", floor=1)
    db_session.add(door)
    db_session.flush()

    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid=card.card_uid, door_id=door.id)

    assert_that(access_granted).described_as(
        "Access should be denied for inactive user").is_false()
    assert_that(reason).described_as(
        "Reason should be INACTIVE_USER").is_equal_to(
            AccessDecisionReason.INACTIVE_USER)

def test_role_has_no_access(db_session: Session):
    """Test role has no access scenario."""
    role = Role(name="Intern", description="Intern with minimal access")
    db_session.add(role)
    db_session.flush()

    user = User(
        name="bobsmith",
        email="bobsmith@example.com",
        status="active",
        role_id=role.id)
    db_session.add(user)
    db_session.flush()

    card = AccessCard(card_uid="no-access-card-789", user_id=user.id, is_active=True)
    db_session.add(card)
    db_session.flush()

    door = Door(name="Finance Room", floor=2, is_restricted=True)
    db_session.add(door)
    db_session.flush()

    access_granted, reason = AccessControlService.check_access(
        db=db_session, card_uid=card.card_uid, door_id=door.id)

    assert_that(access_granted).described_as(
        "Access should be denied for role with no access").is_false()
    assert_that(reason).described_as(
        "Reason should be ROLE_HAS_NO_ACCESS").is_equal_to(
            AccessDecisionReason.ROLE_HAS_NO_ACCESS)

