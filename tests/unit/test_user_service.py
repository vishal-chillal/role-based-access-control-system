"""
Unit tests for user service.
- create user with valid role
- create user with invalid role
- create duplicate user (email)
- get user by ID
- get non-existent user
- update user status
- terminate user
- list users with normal limit and offset
- list users with exceeding limit
- list users with exceeding offset
- list users with negative limit
- list users with negative offset
- list users with zero limit
"""
import random
from sqlalchemy.orm import Session
from app.services.user_service import UserService
from app.core.constants import (
    UserManagementReason,
    RoleManagementReason,
    UserStatus,
)
from app.models.user import User
from app.models.role import Role
from assertpy import assert_that
from tests.factories.user_factory import build_user_payload

def test_create_user_with_valid_role(
    db_session: Session, role_and_door_factory):
    """Test creating a user with a valid role."""
    # First, create a role
    role, _ = role_and_door_factory(
        roles=1, doors=0, prefix="test_create_user_")

    role_id = role[0].id
    
    user_data = build_user_payload(
        prefix="testuser_", role_id=role_id, status=UserStatus.ACTIVE)
    user_create = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"]
        )
    assert_that(user_create).described_as(
        "Created user should not be None").is_not_none()
    assert_that(user_data["name"]).described_as(
        "Name should match").is_equal_to(user_create.name)
    assert_that(user_data["email"]).described_as(
        "Email should match").is_equal_to(user_create.email)
    assert_that(user_data["role_id"]).described_as(
        "Role ID should match").is_equal_to(user_create.role_id)
    assert_that(user_data["status"]).described_as(
        "Status should match").is_equal_to(user_create.status)

def test_create_user_with_invalid_role(db_session: Session):
    """Test creating a user with an invalid role."""
    invalid_role_id = 9999  # Assuming this role ID does not exist
    user_data = build_user_payload(
        prefix="invalidroleuser_", role_id=invalid_role_id, 
        status=UserStatus.ACTIVE)
    
    result = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"]
        )
    assert_that(result).described_as(
        "Result should be ROLE_NOT_FOUND").is_equal_to(
            RoleManagementReason.ROLE_NOT_FOUND)
    
def test_create_duplicate_user(db_session: Session, role_and_door_factory):
    """Test creating a duplicate user (same name)."""
    # First, create a role
    role, _ = role_and_door_factory(
        roles=1, doors=0, prefix="test_duplicate_user_")
    role_id = role[0].id

    user_data = build_user_payload(
        prefix="duplicateuser_", role_id=role_id, status=UserStatus.ACTIVE)
    
    # Create the first user
    first_user = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"]
        )
    assert_that(first_user).described_as(
        "First user creation should succeed").is_instance_of(User)

    # Attempt to create a duplicate user with the same name
    duplicate_user_data = build_user_payload(
        prefix="duplicateuser_", role_id=role_id, status=UserStatus.ACTIVE)
    duplicate_user_data["name"] = first_user.name  # Force same name

    result = UserService.create_user(
        db=db_session,
        name=duplicate_user_data["name"],
        email=duplicate_user_data["email"],
        status=duplicate_user_data["status"],
        role_id=duplicate_user_data["role_id"]
        )
    assert_that(result).described_as(
        "Result should be USER_ALREADY_EXISTS").is_equal_to(
            UserManagementReason.USER_ALREADY_EXISTS)
    
def test_get_user_by_id(db_session: Session, role_and_door_factory):
    """Test retrieving a user by ID."""
    # First, create a role
    role, _ = role_and_door_factory(
        roles=1, doors=0, prefix="test_get_user_")
    role_id = role[0].id

    user_data = build_user_payload(
        prefix="getuser_", role_id=role_id, status=UserStatus.ACTIVE)
    
    # Create the user
    created_user = UserService.create_user(
        db=db_session,
        name=user_data["name"],
        email=user_data["email"],
        status=user_data["status"],
        role_id=user_data["role_id"]
        )
    assert_that(created_user).described_as(
        "User creation for retrieval test should succeed"
        ).is_instance_of(User)

    # Retrieve the user by ID
    retrieved_user = UserService.get_user_by_id(
        db=db_session, user_id=created_user.id)
    
    assert_that(retrieved_user).described_as(
        "Retrieved user should be an instance of User"
        ).is_instance_of(User)
    assert_that(retrieved_user.id).described_as(
        "Retrieved user ID should match").is_equal_to(created_user.id)
    assert_that(user_data["name"]).described_as(
        "Retrieved name should match").is_equal_to(retrieved_user.name)
    assert_that(user_data["email"]).described_as(
        "Retrieved email should match").is_equal_to(retrieved_user.email)
    assert_that(user_data["role_id"]).described_as(
        "Retrieved role ID should match").is_equal_to(retrieved_user.role_id)
    assert_that(user_data["status"]).described_as(
        "Retrieved status should match").is_equal_to(retrieved_user.status)
    
def test_get_nonexistent_user(db_session: Session):
    """Test retrieving a user that does not exist."""
    non_existent_user_id = 9999

    result = UserService.get_user_by_id(
        db=db_session, user_id=non_existent_user_id)
    
    assert_that(result).described_as(
        "Result should be USER_NOT_FOUND").is_equal_to(
            UserManagementReason.USER_NOT_FOUND)
