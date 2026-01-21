"""
Integration tests for user-related API endpoints.
"""

from fastapi.testclient import TestClient
from assertpy import assert_that
from app.main import app
from tests.factories.user_factory import build_user_payload
from app.core.constants import (
    UserStatus, RoleManagementReason, UserManagementReason
)
client = TestClient(app)
    
    
def validate_function(
    payload, response, id=None, expected_status_code=201):
    """
    Helper function to validate data
    """
    user_details = response.json()
    
    assert_that(expected_status_code).described_as(
        "Expected status code is 201").is_equal_to(
            response.status_code)
    assert_that(payload["name"]).described_as(
        "User name expected to match"
    ).is_equal_to(user_details["name"])
    assert_that(payload["email"]).described_as(
        "User email expected to match"
    ).is_equal_to(user_details["email"])
    assert_that(payload["status"]).described_as(
        "User status expected to be match"
    ).is_equal_to(user_details["status"])
    if id:
        assert_that(id).described_as(
            "Id of user is expected to match"
        ).is_equal_to(user_details["id"])

    return user_details
    
    
    
def test_create_get_list_delete_user(role_and_door_factory):
    """ Test creating, retrieving, listing, and deleting roles."""
    # Testbed Setup 
    prefix="test_user_api_"
    roles, _ = role_and_door_factory(
        client=client,
        roles=1,
        doors=0,
        prefix = prefix
    )
    role_id = roles[0]
    # Create payload for User    
    payload =  build_user_payload(
        prefix=prefix,
        role_id=role_id,
    )
    # Create a User
    response = client.post("/users/", json=payload)
    user_details = validate_function(
        payload=payload, response=response
    )
    
    # Retrive User
    response = client.get(f"/users/{user_details['id']}")
    validate_function(
        response=response, payload=payload, expected_status_code=200
    )
    
    # List Users
    response = client.get("/users/")
    assert_that(200).described_as(
        "Listing should return status code 200"
        ).is_equal_to(response.status_code)
    
    # Update status code
    response = client.patch(f"/users/{user_details['id']}/status",
                            json={"status": UserStatus.INACTIVE})
    payload["status"] = UserStatus.INACTIVE
    # assert_that(response.json()["status"]).is_equal_to("asd")
    validate_function(
        payload=payload,
        response=response,
        id=user_details["id"],
        expected_status_code=202
    )
    
    # delete user
    response = client.delete(f"/users/{user_details['id']}")
    assert_that(204).described_as(
        "Deleting user should return 204"
    ).is_equal_to(response.status_code)

    # verify user is terminated
    response = client.get(f"/users/{user_details['id']}")
    payload["status"] = UserStatus.TERMINATED
    validate_function(
        payload=payload,
        response=response,
        id=user_details["id"],
        expected_status_code=200
    )
    
def test_negative_usecases(role_and_door_factory):
    """
    Test some negative cases
    - Create user with invalid role id
    - Delete already deleted user
    - Update invalid status
    - Get Invalid user
    """
    # Testbed Setup 
    prefix="test_negative_user_api_"
    roles, _ = role_and_door_factory(
        client=client,
        roles=1,
        doors=0,
        prefix = prefix
    )
    role_id = roles[0]
    # Create payload for User    
    payload =  build_user_payload(
        prefix=prefix,
        role_id=role_id,
        status=UserStatus.TERMINATED
    )
    # create user with terminated status
    response = client.post("/users/", json=payload)
    user_details = response.json()
    assert_that(201).described_as(
        "user creating should give 201 status code"
    ).is_equal_to(response.status_code)
    assert_that(UserStatus.TERMINATED).described_as(
        "user should be created with terminated status"
    ).is_equal_to(response.json()["status"])
    
    # -------- Test cases start ------------------#
    # # Create user with invalid role id
    invalid_id = 999999
    invalid_role_payload = payload.copy()
    invalid_role_payload["name"] += "_2"
    invalid_role_payload["role_id"] = invalid_id
    response = client.post("/users/", json=invalid_role_payload)
    assert_that(404).described_as(
        "Creating user with invalid role expected to give 404 status code"
    ).is_equal_to(response.status_code)
    assert_that(RoleManagementReason.ROLE_NOT_FOUND).described_as(
        "Creating user with invalid role should give error"
    ).is_equal_to(response.json()["detail"]["reason"])
    
    # # Delete already deleted user
    response = client.delete(f"/users/{user_details['id']}")
    assert_that(400).described_as(
        "user deleting of already terminated user should give 400 status code"
    ).is_equal_to(response.status_code)
    assert_that(UserManagementReason.INVALID_STATUS).described_as(
        "user should be created with terminated status"
    ).is_equal_to(response.json()["detail"]["reason"])
    
    
    
    # # Update invalid status of user
    response = client.patch(f"/users/{user_details['id']}/status",
                            json={"status": UserStatus.ACTIVE})
    assert_that(400).described_as(
        "status updating of terminated user should give 400 status code"
    ).is_equal_to(response.status_code)
    assert_that(UserManagementReason.INVALID_STATUS).described_as(
        "user should be created with terminated status"
    ).is_equal_to(response.json()["detail"]["reason"])
    
    
    # # Get user with invalid user id
    response = client.get(f"/users/{invalid_id}")
    assert_that(404).described_as(
        "Getting user details of invalid user id should give 404 status code"
    ).is_equal_to(response.status_code)
    assert_that(UserManagementReason.USER_NOT_FOUND).described_as(
        "user should be created with terminated status"
    ).is_equal_to(response.json()["detail"]["reason"])
