"""
Unit tests for user service layer.

Tests the business logic for user management operations:
- Create users with valid roles
- Update user status
- Retrieve users by ID
- Terminate users
- Handle errors: invalid roles, duplicates, non-existent users
- Validate status transitions

Test Categories:
- Success cases: valid operations complete correctly
- Error cases: invalid inputs are handled properly
- Edge cases: boundary conditions and state transitions
"""

import pytest
from assertpy import assert_that
from sqlalchemy.orm import Session

from app.core.constants import (
    RoleManagementReason,
    UserManagementReason,
    UserStatus,
)
from app.models.user import User
from app.services.user_service import UserService
from tests.factories.user_factory import build_user_payload


def helper_validate_function(response, user_data):
    """
    Helper function to validate user creation response against input data.

    Compares response fields with original user data to ensure correctness
    of user creation.

    Args:
        response: The created User object or error string.
        user_data: Original user creation data (dict).

    Raises:
        AssertionError: If any field doesn't match expected value.
    """
    assert_that(response).described_as(
        "Response user should not be string"
    ).is_type_of(User)
    assert_that(user_data["name"]).described_as(
        "Name should match"
    ).is_equal_to(response.name)
    assert_that(user_data["email"]).described_as(
        "Email should match"
    ).is_equal_to(response.email)
    assert_that(user_data["role_id"]).described_as(
        "Role ID should match"
    ).is_equal_to(response.role_id)
    assert_that(user_data["status"]).described_as(
        "Status should match"
    ).is_equal_to(response.status)


def helper_factory_function(
    db_session: Session, prefix: str, role_and_door_factory
):
    """
    Helper function to create test role for user service tests.

    Creates a test role using the provided factory to use in user creation tests.

    Args:
        db_session: SQLAlchemy database session.
        prefix: Prefix for test resource names.
        role_and_door_factory: Factory fixture to create roles and doors.

    Returns:
        tuple: (role_id, role_object) from factory creation.
    """
    role, _ = role_and_door_factory(
        roles=1, doors=0, prefix="test_create_user_"
    )

    role_id = role[0].id

    user_data = build_user_payload(
        prefix="testuser_", role_id=role_id, status=UserStatus.ACTIVE
    )
    user_create_resp = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"],
    )
    return user_create_resp, user_data


# ------------------ Positive tests ---------------------- #


def test_create_user_with_valid_role(
    db_session: Session, role_and_door_factory
):
    """Test creating a user with a valid role."""
    # setup
    user_create_resp, user_data = helper_factory_function(
        db_session, "test_create_user_", role_and_door_factory
    )
    # validation
    helper_validate_function(response=user_create_resp, user_data=user_data)


def test_update_user_status(db_session: Session, role_and_door_factory):
    """Update status of the user"""
    # create user
    user_create_resp, user_data = helper_factory_function(
        db_session, "test_update_user_", role_and_door_factory
    )
    assert_that(user_data["status"]).described_as(
        "Status should match"
    ).is_equal_to(user_create_resp.status)

    # update user status
    update_user_resp = UserService.update_user_status(
        db=db_session,
        user_id=user_create_resp.id,
        status_data=UserStatus.INACTIVE,
    )
    user_data["status"] = UserStatus.INACTIVE
    helper_validate_function(response=update_user_resp, user_data=user_data)


def test_get_user_by_id(db_session: Session, role_and_door_factory):
    """Test retrieving a user by ID."""
    # Create user
    user_create_resp, user_data = helper_factory_function(
        db_session, "test_get_user_", role_and_door_factory
    )

    # Retrieve the user by ID
    retrieved_user = UserService.get_user_by_id(
        db=db_session, user_id=user_create_resp.id
    )

    # Validate response
    helper_validate_function(response=retrieved_user, user_data=user_data)


def test_delete_user(db_session: Session, role_and_door_factory):
    """Test delete user by its it"""
    # Create user
    user_create_resp, user_data = helper_factory_function(
        db_session, "test_delete_user_", role_and_door_factory
    )
    # Delete user
    UserService.delete_user(db=db_session, user_id=user_create_resp.id)

    # Retrieve the user by ID
    retrieved_user = UserService.get_user_by_id(
        db=db_session, user_id=user_create_resp.id
    )

    user_data["status"] = UserStatus.TERMINATED
    helper_validate_function(response=retrieved_user, user_data=user_data)


def test_list_users(db_session: Session, user_factory):
    """Test listing of users"""
    # get old users
    response = UserService.list_users(db=db_session, limit=20)
    old_user_count = len(response)

    users = user_factory(users=2, prefix="test_user_list_")
    print(len(users), users[0].name, "asdadada")

    # listing of users after new user creation
    response = UserService.list_users(db=db_session, limit=20)
    assert_that(len(response)).described_as(
        f"Total users listed should be {len(users) + old_user_count}"
    ).is_equal_to(2 + old_user_count)


# ------------------------ Negative Tests ------------------------------ #


def test_create_user_with_invalid_status(
    db_session: Session, role_and_door_factory
):
    """Test creating user with invalid user status"""
    # First, create a role
    role, _ = role_and_door_factory(
        roles=1, doors=0, prefix="test_create_user_"
    )
    role_id = role[0].id
    invalid_status = "INVALID"
    user_data = build_user_payload(
        prefix="invalid_status_user_", role_id=role_id, status=invalid_status
    )
    user_create_resp = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"],
    )

    assert_that(user_create_resp).described_as(
        "Created user should not be None"
    ).is_not_none()
    assert_that(UserManagementReason.INVALID_STATUS).described_as(
        "Name should match"
    ).is_equal_to(user_create_resp)


def test_create_user_with_invalid_role(db_session: Session):
    """Test creating a user with an invalid role."""
    invalid_role_id = 9999  # Assuming this role ID does not exist
    user_data = build_user_payload(
        prefix="invalid_role_user_",
        role_id=invalid_role_id,
        status=UserStatus.ACTIVE,
    )

    result = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"],
    )
    assert_that(result).described_as(
        "Result should be ROLE_NOT_FOUND"
    ).is_equal_to(RoleManagementReason.ROLE_NOT_FOUND)


def test_create_duplicate_user(db_session: Session, role_and_door_factory):
    """Test creating a duplicate user (same name)."""
    # Create user
    user_create_resp, user_data = helper_factory_function(
        db_session, "test_duplicate_user_", role_and_door_factory
    )
    # validate
    helper_validate_function(response=user_create_resp, user_data=user_data)

    result = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"],
    )
    assert_that(result).described_as(
        "Result should be USER_ALREADY_EXISTS"
    ).is_equal_to(UserManagementReason.USER_ALREADY_EXISTS)


@pytest.mark.parametrize("status_data", ["TERMINATED", "INVALID STATUS"])
def test_invalid_status(
    db_session: Session, role_and_door_factory, status_data
):
    """Test invalid status update"""
    # Create user
    user_create_resp, user_data = helper_factory_function(
        db_session, "test_duplicate_user_", role_and_door_factory
    )
    # validate
    helper_validate_function(response=user_create_resp, user_data=user_data)

    result = UserService.update_user_status(
        db=db_session, user_id=user_create_resp.id, status_data=status_data
    )
    assert_that(result).described_as(
        "Error msg is expected to be Invalid Status"
    ).is_equal_to(UserManagementReason.INVALID_STATUS)


@pytest.mark.parametrize("data", ["DELETE", "GET", "UPDATE"])
def test_nonexistant_user(db_session: Session, data):
    """Test deletion of invalid user"""
    non_existent_user_id = 9999

    if data == "DELETE":
        result = UserService.delete_user(
            db=db_session, user_id=non_existent_user_id
        )
    elif data == "GET":
        result = UserService.get_user_by_id(
            db=db_session, user_id=non_existent_user_id
        )

    elif data == "UPDATE":
        result = UserService.update_user_status(
            db=db_session,
            user_id=non_existent_user_id,
            status_data=UserStatus.INACTIVE,
        )

    assert_that(result).described_as(
        "Result should be USER_NOT_FOUND"
    ).is_equal_to(UserManagementReason.USER_NOT_FOUND)
