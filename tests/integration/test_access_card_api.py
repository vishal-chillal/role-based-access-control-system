"""
Integration tests for access-card–related API endpoints.
"""

from assertpy import assert_that
from fastapi.testclient import TestClient

from app.core.constants import (
    AccessCardManagementReason,
    UserManagementReason,
    UserStatus,
)
from app.main import app

client = TestClient(app)


# ---------------------------
# Helpers
# ---------------------------


def validate_access_card(payload, response, expected_status_code=201):
    """
    Validate access card response payload
    """
    assert_that(response.status_code).is_equal_to(expected_status_code)

    data = response.json()

    assert_that(data["card_uid"]).is_equal_to(payload["card_uid"])
    assert_that(data["user_id"]).is_equal_to(payload["user_id"])
    assert_that(data["is_active"]).is_equal_to(payload["is_active"])

    return data


# ---------------------------
# Positive Flow
# ---------------------------


def test_create_get_list_update_delete_access_card(
    user_factory,
    access_card_factory,
):
    """
    Full lifecycle test for access card APIs
    """

    # Create user
    users = user_factory(client=client, users=1)
    user_id = users[0]["id"]

    # Create access card
    cards = access_card_factory(
        client=client,
        cards=1,
        user_id=user_id,
        is_active=True,
    )

    access_card = cards[0]
    card_id = access_card["id"]

    # Get access card
    response = client.get(f"/api/v1/access-cards/{card_id}")
    assert_that(response.status_code).is_equal_to(200)
    assert_that(response.json()["id"]).is_equal_to(card_id)

    # List access cards
    response = client.get("/api/v1/access-cards/")
    assert_that(response.status_code).is_equal_to(200)
    assert_that(len(response.json())).is_greater_than_or_equal_to(1)

    # Update access card state
    response = client.patch(
        f"/api/v1/access-cards/{card_id}/state",
        json={"is_active": False},
    )
    assert_that(response.status_code).is_equal_to(200)
    assert_that(response.json()["is_active"]).is_false()

    # Delete access card
    response = client.delete(f"/api/v1/access-cards/{card_id}")
    assert_that(response.status_code).is_equal_to(204)

    # Verify deletion
    response = client.get(f"/api/v1/access-cards/{card_id}")
    assert_that(response.status_code).is_equal_to(404)
    assert_that(response.json()["detail"]["reason"]).is_equal_to(
        AccessCardManagementReason.CARD_NOT_FOUND
    )


# ---------------------------
# Negative Cases
# ---------------------------


def test_access_card_negative_cases(
    user_factory,
    access_card_factory,
):
    """
    Test negative scenarios for access card APIs
    """

    # Create user
    users = user_factory(client=client, users=1)
    user_id = users[0]["id"]

    # Create card
    cards = access_card_factory(
        client=client,
        cards=1,
        user_id=user_id,
    )
    card = cards[0]

    # Duplicate card UID
    response = client.post(
        "/api/v1/access-cards/",
        json={
            "card_uid": card["card_uid"],
            "user_id": user_id,
            "is_active": True,
        },
    )
    assert_that(response.status_code).is_equal_to(409)
    assert_that(response.json()["detail"]["reason"]).is_equal_to(
        AccessCardManagementReason.CARD_ALREADY_EXISTS
    )

    # Invalid user ID
    response = client.post(
        "/api/v1/access-cards/",
        json={
            "card_uid": "invalid-user-card",
            "user_id": 999999,
            "is_active": True,
        },
    )
    assert_that(response.status_code).is_equal_to(404)
    assert_that(response.json()["detail"]["reason"]).is_equal_to(
        UserManagementReason.USER_NOT_FOUND
    )

    # Deactivate user → activate card should fail
    response = client.patch(
        f"/api/v1/users/{user_id}/status",
        json={"status": UserStatus.INACTIVE},
    )
    assert_that(response.status_code).is_equal_to(200)

    response = client.patch(
        f"/api/v1/access-cards/{card['id']}/state",
        json={"is_active": True},
    )
    assert_that(response.status_code).is_equal_to(400)
    assert_that(response.json()["detail"]["reason"]).is_equal_to(
        UserManagementReason.INVALID_STATUS
    )


def test_delete_non_existant_access_card():
    """
    Test delete operation of non-existant access card
    """
    invalid_access_card = 999999  # assuming invalid access card
    # Delete access card
    response = client.delete(f"/api/v1/access-cards/{invalid_access_card}")
    assert_that(response.status_code).is_equal_to(404)
    assert_that(AccessCardManagementReason.CARD_NOT_FOUND).described_as(
        "Access card id should not be found"
    ).is_equal_to(response.json()["detail"]["reason"])
