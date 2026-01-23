"""
Integration tests for the access control API endpoint.

Tests the /api/v1/access/check endpoint which determines whether a user
with a specific access card can enter a specific door based on:
- Card validity and status
- User status (active/inactive/terminated)
- Role-to-door access mappings

Test Coverage:
    - Access denied for invalid/inactive cards
    - Access denied for inactive users
    - Access denied when role lacks door access
    - Access granted when all conditions are met
    - End-to-end workflow from setup to access check
"""

from fastapi.testclient import TestClient
from assertpy import assert_that

from app.main import app
from app.core.constants import AccessDecisionReason

client = TestClient(app)

def test_access_check_invalid_card():
    """
    Test access check with an invalid card UID.

    Verifies that access is denied with 401 status when using a
    non-existent card UID.

    Expected:
        - Status code: 401 Unauthorized
        - access_granted: False
        - reason: INVALID_OR_INACTIVE_CARD
    """
    payload = {
        "card_uid": "non-existent-card-uid",
        "door_id": 1
    }
    response = client.post("/api/v1/access/check", json=payload)

    assert_that(response.status_code).described_as(
        "HTTP status code should indicate access denied").is_equal_to(401)

    data = response.json()
    assert_that(data["detail"]["access_granted"]).described_as(
        "Access should be denied for invalid card").is_false()
    assert_that(data["detail"]["reason"]).described_as(
        "Reason should be INVALID_CARD").is_equal_to(
            AccessDecisionReason.INVALID_OR_INACTIVE_CARD)
    
def test_end_to_end_valid_access(
    role_and_door_factory, user_factory, access_card_factory):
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
    # create role and door
    roles, doors = role_and_door_factory(
        client=client,
        roles=1,
        doors=2,
        prefix=prefix
    )
    
    # create users
    users = user_factory(
        client=client,
        users=1,
        prefix=prefix,
        role_id=roles[0]
    )
    
    # create access card
    cards = access_card_factory(
        client=client,
        cards=1,
        prefix=prefix,
        user_id=users[0]["id"]
    )
    
    # try to access the door
    resp = client.post("/api/v1/access/check", json={
        "card_uid": cards[0]["card_uid"],
        "door_id": doors[0]
    })
    assert_that(403).is_equal_to(resp.status_code)
    assert_that(AccessDecisionReason.ROLE_HAS_NO_ACCESS).is_equal_to(
        resp.json()["detail"]["reason"]
    )
    
    # give access of the door to the role(map door to the role)
    response = client.post(f"/api/v1/roles/{roles[0]}/doors/{doors[0]}")
    assert_that(201).described_as(
        "Assign door to role API should return 201").is_equal_to(
            response.status_code)

    # access the door
    resp = client.post("/api/v1/access/check", json={
        "card_uid": cards[0]["card_uid"],
        "door_id": doors[0]
    })
    assert_that(200).is_equal_to(resp.status_code)
    assert_that(AccessDecisionReason.ACCESS_GRANTED).is_equal_to(
        resp.json()["reason"]
    )
        