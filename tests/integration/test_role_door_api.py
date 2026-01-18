"""
Integration tests for Role-Door API endpoints.
- Assigning doors to roles via API.
- Revoking doors from roles via API.
- Listing doors for a role via API.
"""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.core.constants import (
    RoleDoorMappingReason,
    RoleManagementReason,
    DoorManagementReason
)

from app.main import app
from app.models.role_door_access import RoleDoorAccess
from assertpy import assert_that

client = TestClient(app)

def setup_role_and_door():
    """Helper function to create a role and a door for testing via API."""
    # Create Role
    role_payload = {
        "name": "Integration Test Role",
        "description": "Role for integration testing"
    }
    role_response = client.post("/roles/", json=role_payload)
    assert_that(role_response.status_code).described_as(
        "Role creation via API should return 201").is_equal_to(201)
    role_id = role_response.json()["id"]

    # Create two Doors
    door_payload = {
        "name": "Integration Test Door",
        "floor": 1,
        "is_restricted": False
    }
    door_response = client.post("/doors/", json=door_payload)
    assert_that(door_response.status_code).described_as(
        "Door creation via API should return 201").is_equal_to(201)
    door_id = door_response.json()["id"]
    
    door_payload_2 = {
        "name": "Integration Test Door 2",
        "floor": 2,
        "is_restricted": True
    }
    door_response_2 = client.post("/doors/", json=door_payload_2)
    assert_that(door_response_2.status_code).described_as(
        "Second door creation via API should return 201").is_equal_to(201)
    door_id_2 = door_response_2.json()["id"]

    return role_id, door_id, door_id_2

def test_assing_list_revoke_role_door_api():
    """Test assigning, listing, and revoking doors for a role via API."""

    role_id, door_id, door_id_2  = setup_role_and_door()

    # Assign door to role
    response = client.post(f"/roles/{role_id}/doors/{door_id}")
    assert_that(response.status_code).described_as(
        "Assign door to role API should return 201").is_equal_to(201)
    mapping_data = response.json()
    assert_that(mapping_data['role_id']).described_as(
        "Assigned mapping role_id should match").is_equal_to(role_id)
    assert_that(mapping_data['door_id']).described_as(
        "Assigned mapping door_id should match").is_equal_to(door_id)

    # List doors for role
    response = client.get(f"/roles/{role_id}/doors")
    assert_that(response.status_code).described_as(
        "List doors for role API should return 200").is_equal_to(200)
    doors_list = response.json()
    assert_that(doors_list).described_as(
        "Doors list should contain one door").is_length(1)
    assert_that(doors_list[0]['id']).described_as(
        "Listed door id should match assigned door id").is_equal_to(door_id)

    # Assign second door to role
    response = client.post(f"/roles/{role_id}/doors/{door_id_2}")
    assert_that(response.status_code).described_as(
        "Assign second door to role API should return 201").is_equal_to(201)

    # List doors for role again
    response = client.get(f"/roles/{role_id}/doors")
    assert_that(response.status_code).described_as(
        "List doors for role API after second assignment should return 200"
    ).is_equal_to(200)
    doors_list = response.json()
    assert_that(doors_list).described_as(
        "Doors list should contain two doors").is_length(2)
    assert_that([door['id'] for door in doors_list]).described_as(
        "Listed door ids should match assigned door ids"
    ).contains(door_id, door_id_2)

    # Revoke first door from role
    response = client.delete(f"/roles/{role_id}/doors/{door_id}")
    assert_that(response.status_code).described_as(
        "Revoke door from role API should return 200").is_equal_to(200)

    # Verify revocation by listing again
    response = client.get(f"/roles/{role_id}/doors")
    assert_that(response.status_code).described_as(
        "List doors for role after revocation should return 200").is_equal_to(200)
    doors_list_after_revoke = response.json()
    assert_that(doors_list_after_revoke).described_as(
        "Doors list should contain one door after revocation").is_length(1)