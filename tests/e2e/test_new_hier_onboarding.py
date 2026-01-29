"""
End to end test for new hier onboarding.

This test ensures that the administrative chain works from start to finish.

    Steps:
        - Create a Role (e.g., "Engineering").
        - Create a Door (e.g., "Server Room").
        - Link the Role to the Door.
        - Create a User and assign the "Engineering" Role.
        - Issue an Access Card to that User.
    Verification:
        Call the /access/check endpoint with the new Card ID and Door ID.
        It must return GRANTED.
"""

from assertpy import assert_that
from fastapi.testclient import TestClient

from app.core.constants import AccessDecisionReason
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
    4. Verify access denied before role-door mapping
    5. Map door to role (grant access)
    6. Verify access granted after mapping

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
    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id,
        status_code=403,
        reason=AccessDecisionReason.ROLE_HAS_NO_ACCESS,
    )

    # give access of the door to the role(map door to the role)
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

    # give 2nd access card to user
    # create access card
    card_resp_2 = client.post(
        "api/v1/access-cards/",
        json=build_access_card_payload(prefix=prefix, user_id=user_id),
    )
    assert_that(201).described_as(
        "2nd Access card is created for the user"
    ).is_equal_to(card_resp_2.status_code)
    card_details = card_resp_2.json()
    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )
