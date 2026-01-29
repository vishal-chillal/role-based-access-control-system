"""
Testing that access changes propagate instantly, so to remove access of a role"

    Steps:

        Ensure "HR" role has access to the "Finance Room" and "HR room"

        Verify all Users with "HR" role gets GRANTED for both doors.

        Delete the Role-Door mapping for HR -> Finance Room.

    Verification:
        1: Call /access/check for the Finance door.
        Result must now be DENIED.
        2: Call /access/check for the HR door.
        Result must now be GRANTED.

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
    1. Create role and 2 doors
    2. Create 2 users with the same role
    3. Create access cards linked to userss
    4. Map both doors to role (grant access)
    5. Verify access granted for both the doors using both access cards
    6. Delete Role door mapping for 1 room
    7. Verify access denied after mapping deletion for both the cards
    8. Verify access granted to 2nd room (as its mapping is unchanged)

    This test demonstrates the full permission revocation control system.
    """
    prefix = "test_e2e_"
    # create role
    role_resp = client.post(
        "api/v1/roles/", json=build_role_payload(prefix=prefix)
    )
    role_id = role_resp.json()["id"]

    # create 2 doors
    door_resp = client.post(
        "api/v1/doors", json=build_door_payload(prefix=prefix)
    )
    door_id_1 = door_resp.json()["id"]

    door_resp = client.post(
        "api/v1/doors", json=build_door_payload(prefix=prefix)
    )
    door_id_2 = door_resp.json()["id"]

    # create 2 users using the role
    user_resp = client.post(
        "api/v1/users", json=build_user_payload(prefix=prefix, role_id=role_id)
    )
    user_id_1 = user_resp.json()["id"]
    # create 2 users using the role
    user_resp = client.post(
        "api/v1/users", json=build_user_payload(prefix=prefix, role_id=role_id)
    )
    user_id_2 = user_resp.json()["id"]

    # create access cards
    card_resp = client.post(
        "api/v1/access-cards/",
        json=build_access_card_payload(prefix=prefix, user_id=user_id_1),
    )
    card_details = card_resp.json()

    card_resp = client.post(
        "api/v1/access-cards/",
        json=build_access_card_payload(prefix=prefix, user_id=user_id_2),
    )
    card_details_2 = card_resp.json()

    # create door mapping for door 1
    response = client.post(f"/api/v1/roles/{role_id}/doors/{door_id_1}")
    assert_that(201).described_as(
        "Assign first door to role API should return 201"
    ).is_equal_to(response.status_code)

    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id_1,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )
    check_access(
        card_uid=card_details_2["card_uid"],
        door_id=door_id_1,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )

    # create door mapping for door 2
    response = client.post(f"/api/v1/roles/{role_id}/doors/{door_id_2}")
    assert_that(201).described_as(
        "Assign second door to role API should return 201"
    ).is_equal_to(response.status_code)

    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id_2,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )
    check_access(
        card_uid=card_details_2["card_uid"],
        door_id=door_id_2,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )

    # After management decision, remove door 1 access from that role
    response = client.delete(f"api/v1/roles/{role_id}/doors/{door_id_1}")
    assert_that(204).described_as(
        "Revoking access of the role from a door API should return 204"
    ).is_equal_to(response.status_code)

    # check both the users should not have access
    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id_1,
        status_code=403,
        reason=AccessDecisionReason.ROLE_HAS_NO_ACCESS,
    )
    check_access(
        card_uid=card_details_2["card_uid"],
        door_id=door_id_1,
        status_code=403,
        reason=AccessDecisionReason.ROLE_HAS_NO_ACCESS,
    )

    # second door should still be accessible
    check_access(
        card_uid=card_details["card_uid"],
        door_id=door_id_2,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )
    check_access(
        card_uid=card_details_2["card_uid"],
        door_id=door_id_2,
        status_code=200,
        reason=AccessDecisionReason.ACCESS_GRANTED,
    )
