"""
Integration tests for user-related API endpoints.
"""

from fastapi.testclient import TestClient
from assertpy import assert_that
from app.main import app
from tests.factories.user_factory import build_user_payload
from app.core.constants import UserStatus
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
    
    payload["status"] = UserStatus.INACTIVE
    # Update status code
    response = client.patch(f"/users/{user_details['id']}/status",
                            json={"status": payload["status"]})
    validate_function(
        payload=payload,
        response=response,
        id=user_details["id"],
        expected_status_code=202
    )
    
    # delete user
    response = client.delete(f"/users/{user_details['id']}")
    payload["status"] = UserStatus.TERMINATED
    print(response)
    # validate_function(
    #     payload=payload,
    #     response=response,
    #     id=user_details["id"],
    #     expected_status_code=204
    # )
    
    