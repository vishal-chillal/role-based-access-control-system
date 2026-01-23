"""
Integration tests for Door API endpoints.
"""

from fastapi.testclient import TestClient
from assertpy import assert_that
from app.main import app
from app.core.constants import DoorManagementReason


client = TestClient(app)

def test_create_get_list_delete_door():
    """Test creating, retrieving, listing, and deleting doors."""
    # Create a door
    payload = {
        "name": "Entrance Door",
        "floor": 3,
        "is_restricted": False
    }
    create_response = client.post("/api/v1/doors/", json=payload)
    assert_that(create_response.status_code).described_as(
        "Door creation should return status code 201").is_equal_to(201)
    door_id = create_response.json()["id"]
    assert_that(create_response.json()["name"]).described_as(
        "Created door name should match").is_equal_to(payload["name"])
    assert_that(create_response.json()["floor"]).described_as(
        "Created door floor should match").is_equal_to(payload["floor"])
    assert_that(create_response.json()["is_restricted"]).described_as(
        "Created door is_restricted should match").is_equal_to(
            payload["is_restricted"])
    
    # Retrieve the created door
    get_response = client.get(f"/api/v1/doors/{door_id}")
    assert_that(get_response.status_code).described_as(
        "Retrieving door should return status code 200").is_equal_to(200)
    data = get_response.json()
    assert_that(data["id"]).described_as(
        "Retrieved door ID should match").is_equal_to(door_id)
    assert_that(data["name"]).described_as(
        "Retrieved door name should match").is_equal_to(payload["name"])
    assert_that(data["floor"]).described_as(
        "Retrieved door floor should match").is_equal_to(payload["floor"])
    assert_that(data["is_restricted"]).described_as(
        "Retrieved door is_restricted should match").is_equal_to(
            payload["is_restricted"])

    # list all doors and check if the created door is in the list
    list_response = client.get("/api/v1/doors/")
    assert_that(list_response.status_code).described_as(
        "Listing doors should return status code 200").is_equal_to(200)
    doors = list_response.json()
    assert_that(any(door["id"] == door_id for door in doors)).described_as(
        "Created door should be in the list of doors").is_true()
    
    # Finally, delete the created door
    delete_response = client.delete(f"/api/v1/doors/{door_id}")
    assert_that(delete_response.status_code).described_as(
        "Deleting door should return status code 204").is_equal_to(204)

    # Verify the door has been deleted
    get_after_delete_resp = client.get(f"/api/v1/doors/{door_id}")
    assert_that(get_after_delete_resp.status_code).described_as(
        "Retrieving deleted door, expected status code 404").is_equal_to(404)
    assert_that(get_after_delete_resp.json()["detail"]["reason"]).described_as(
        "Reason for not found should be DOOR_NOT_FOUND").is_equal_to(
            DoorManagementReason.DOOR_NOT_FOUND)

def test_get_nonexistent_door():
    """Test retrieving a door that does not exist."""
    non_existent_door_id = 99999
    response = client.get(f"/api/v1/doors/{non_existent_door_id}")
    assert_that(response.status_code).described_as(
        "Retrieving non-existent door, expected status code 404"
        ).is_equal_to(404)
    assert_that(response.json()["detail"]["reason"]).described_as(
        "Reason for not found should be DOOR_NOT_FOUND").is_equal_to(
            DoorManagementReason.DOOR_NOT_FOUND)

def test_delete_nonexistent_door():
    """Test deleting a door that does not exist."""
    non_existent_door_id = 99999
    response = client.delete(f"/api/v1/doors/{non_existent_door_id}")
    assert_that(response.status_code).described_as(
        "Deleting non-existent door, expected status code 404"
        ).is_equal_to(404)
    assert_that(response.json()["detail"]["reason"]).described_as(
        "Reason for not found should be DOOR_NOT_FOUND").is_equal_to(
            DoorManagementReason.DOOR_NOT_FOUND)
    
def test_duplicate_door_creation():
    """Test creating duplicate door"""
    # Create a door
    payload = {
        "name": "Entrance Door",
        "floor": 3,
        "is_restricted": False
    }
    create_response = client.post("/api/v1/doors/", json=payload)
    assert_that(create_response.status_code).described_as(
        "Door creation should return status code 201").is_equal_to(201)

    # create duplicate door
    create_response = client.post("/api/v1/doors/", json=payload)
    assert_that(409).described_as(
        "Duplicate door creation should return status code 409"
    ).is_equal_to(create_response.status_code)
    
    assert_that(DoorManagementReason.DOOR_ALREADY_EXISTS).described_as(
        "Duplicate door creation should return reaso: Door already exists"
    ).is_equal_to(create_response.json()["detail"]["reason"])
    
    
    