"""
Integration tests for the access API.
"""

from fastapi.testclient import TestClient
from assertpy import assert_that

from app.main import app
from app.core.constants import AccessDecisionReason

client = TestClient(app)

def test_access_check_invalid_card():
    """Test access check with an invalid card UID."""
    payload = {
        "card_uid": "non-existent-card-uid",
        "door_id": 1
    }
    response = client.post("/access/check", json=payload)

    assert_that(response.status_code).described_as(
        "HTTP status code should indicate access denied").is_equal_to(401)

    data = response.json()
    assert_that(data["detail"]["access_granted"]).described_as(
        "Access should be denied for invalid card").is_false()
    assert_that(data["detail"]["reason"]).described_as(
        "Reason should be INVALID_CARD").is_equal_to(
            AccessDecisionReason.INVALID_OR_INACTIVE_CARD)