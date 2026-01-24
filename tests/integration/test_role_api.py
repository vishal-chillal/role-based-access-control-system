"""
Integration tests for role-related API endpoints.
"""

from assertpy import assert_that
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_get_list_delete_role():
    """Test creating, retrieving, listing, and deleting roles."""
    # Create a role
    payload = {
        "name": "Admin",
        "description": "System administrator with full access",
    }
    create_response = client.post("/api/v1/roles/", json=payload)
    role_id = create_response.json()["id"]
    assert_that(create_response.status_code).described_as(
        "Role creation should return status code 201"
    ).is_equal_to(201)
    assert_that(create_response.json()["name"]).described_as(
        "Created role name should match"
    ).is_equal_to(payload["name"])
    assert_that(create_response.json()["description"]).described_as(
        "Created role description should match"
    ).is_equal_to(payload["description"])

    # Retrieve the created role
    get_response = client.get(f"/api/v1/roles/{role_id}")
    assert_that(get_response.status_code).described_as(
        "Retrieving role should return status code 200"
    ).is_equal_to(200)
    data = get_response.json()
    assert_that(data["id"]).described_as(
        "Retrieved role ID should match"
    ).is_equal_to(role_id)
    assert_that(data["name"]).described_as(
        "Retrieved role name should match"
    ).is_equal_to(payload["name"])
    assert_that(data["description"]).described_as(
        "Retrieved role description should match"
    ).is_equal_to(payload["description"])

    # list all roles and check if the created role is in the list
    list_response = client.get("/api/v1/roles/")
    assert_that(list_response.status_code).described_as(
        "Listing roles should return status code 200"
    ).is_equal_to(200)
    roles = list_response.json()
    assert_that(any(role["id"] == role_id for role in roles)).described_as(
        "Created role should be in the list of roles"
    ).is_true()

    # Finally, delete the created role
    delete_response = client.delete(f"/api/v1/roles/{role_id}")
    assert_that(delete_response.status_code).described_as(
        "Deleting role should return status code 204"
    ).is_equal_to(204)

    # Verify the role has been deleted
    get_after_delete_resp = client.get(f"/api/v1/roles/{role_id}")
    assert_that(get_after_delete_resp.status_code).described_as(
        "Retrieving deleted role, expected status code 404"
    ).is_equal_to(404)
    assert_that(get_after_delete_resp.json()["detail"]["reason"]).described_as(
        "Reason should indicate role not found"
    ).is_equal_to("ROLE_NOT_FOUND")


def test_get_nonexistent_role():
    """Test retrieving a non-existent role."""
    non_existent_role_id = 9999
    response = client.get(f"/api/v1/roles/{non_existent_role_id}")
    assert_that(response.status_code).described_as(
        "Retrieving non-existent role,  expected status code 404"
    ).is_equal_to(404)
    assert_that(response.json()["detail"]["reason"]).described_as(
        "Reason should indicate role not found"
    ).is_equal_to("ROLE_NOT_FOUND")


def test_delete_nonexistent_role():
    """Test deleting a non-existent role."""
    non_existent_role_id = 9999
    response = client.delete(f"/api/v1/roles/{non_existent_role_id}")
    assert_that(response.status_code).described_as(
        "Deleting non-existent role, expected status code 404"
    ).is_equal_to(404)
    assert_that(response.json()["detail"]["reason"]).described_as(
        "Reason should indicate role not found"
    ).is_equal_to("ROLE_NOT_FOUND")
