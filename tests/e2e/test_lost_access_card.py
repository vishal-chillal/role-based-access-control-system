"""
Testing the state machine of the hardware (cards) independently of the user.

    Steps:

        Identify a User who currently has access to a Door.

        Update the Access Card status to LOST or INACTIVE.

    Verification: Call /access/check. Result must be DENIED. Then, issue a new card to the same user and verify access is GRANTED again.
"""

from assertpy import assert_that
from fastapi.testclient import TestClient

from app.core.constants import (
    AccessDecisionReason,
)
from app.main import app
from tests.factories.access_card_factory import build_access_card_payload
from tests.factories.door_factory import build_door_payload
from tests.factories.role_factory import build_role_payload
from tests.factories.user_factory import build_user_payload

client = TestClient(app)


def check_access(
    card_uid: str, door_id: int, status_code: int, reason: str
) -> None:
    """
    Helper function to check access of the access card.
    - Check access
    - Verify Status code
    - Verify Reason
    Args:
        card_uid(str): Unique indentitifier of the access card
        door_id(id): Integer door id of the door
        status_code(int): Status code for the verification of response status code
        reason(str): String reason response verification
    """

    # try to access the door
    resp = client.post(
        "/api/v1/access/check",
        json={"card_uid": card_uid, "door_id": door_id},
    )
    assert_that(status_code).is_equal_to(resp.status_code)
    if status_code != 200:
        assert_that(reason).is_equal_to(resp.json()["detail"]["reason"])
    else:
        assert_that(reason).is_equal_to(resp.json()["reason"])


def test_end_to_end_valid_access():
    """
    Test the complete access check workflow from setup to verification.

    Verifies the end-to-end flow:
    1. Create role and doors
    2. Create user with role
    3. Create access card linked to user
    4. Map door to role (grant access)
    5. Verify access granted before card state change
    6. Set is_acrive state of card as false
    7. Verify access denied after card state change
    8. Create new active access card and assign to user
    9. Verify access granted

    This test demonstrates the full access control system in action.
    """
    prefix = "test_e2e_"
    # create role
    role_resp = client.post(
        "api/v1/roles/", json=build_role_payload(prefix=prefix)
    )
    role_id = role_resp.json()["id"]

    # create door
    door_resp = client.post(
        "api/v1/doors", json=build_door_payload(prefix=prefix)
    )
    door_id = door_resp.json()["id"]

    # create user using the role
    user_resp = client.post(
        "api/v1/users", json=build_user_payload(prefix=prefix, role_id=role_id)
    )
    user_id = user_resp.json()["id"]

    # create access card
    card_resp = client.post(
        "api/v1/access-cards/",
        json=build_access_card_payload(prefix=prefix, user_id=user_id),
    )
    card_details = card_resp.json()
    response = client.post(f"/api/v1/roles/{role_id}/doors/{door_id}")
    assert_that(201).described_as(
        "Assign door to role API should return 201"
    ).is_equal_to(response.status_code)

    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )

    # after card is stolen/lost change card is_active state to false
    response = client.patch(
        f"api/v1/access-cards/{card_details['id']}/state",
        json={"is_active": False},
    )
    assert_that(200).described_as(
        "Deactivating access card API should return 200"
    ).is_equal_to(response.status_code)
    card_details = response.json()

    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id,
        status_code=401,
        reason=AccessDecisionReason.INVALID_OR_INACTIVE_CARD,
    )

    # Create 2nd access card for the active user
    card_2_resp = client.post(
        "api/v1/access-cards/",
        json=build_access_card_payload(prefix=prefix, user_id=user_id),
    )
    assert_that(201).described_as(
        "Access card creation should pass for active user"
    ).is_equal_to(card_2_resp.status_code)
    card_details = card_2_resp.json()

    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )
