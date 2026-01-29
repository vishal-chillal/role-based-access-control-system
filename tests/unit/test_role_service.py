"""
Unit tests for role service:
- Creating roles.
- Retrieving roles by ID.
- Deleting roles.
- Handling role not found scenarios.
- Listing roles with pagination.
- Handling edge cases like empty results and limits exceeding total roles.
- Validating the correctness of returned roles based on pagination parameters.
"""

from assertpy import assert_that
from sqlalchemy.orm import Session

from app.core.constants import RoleManagementReason
from app.models.role import Role
from app.models.user import User
from app.services.role_door_service import RoleDoorMappingService
from app.services.role_service import RoleService
from app.services.user_service import UserService
from tests.factories.role_factory import build_role_payload
from tests.factories.user_factory import build_user_payload


def test_create_role(db_session: Session):
    """Test creating a new role."""
    role = RoleService.create_role(
        db=db_session, name="Manager", description="Manages team operations"
    )
    assert_that(role).described_as("Role should not be None").is_instance_of(
        Role
    )
    assert_that(role.name).described_as(
        "Role name should be Manager"
    ).is_equal_to("Manager")
    assert_that(role.description).described_as(
        "Role description should be Manages team operations"
    ).is_equal_to("Manages team operations")


def test_create_existing_role(db_session: Session):
    """Test creating a role that already exists."""
    RoleService.create_role(
        db=db_session, name="Employee", description="Regular employee role"
    )
    role = RoleService.create_role(
        db=db_session, name="Employee", description="Duplicate role"
    )
    assert_that(role).described_as(
        "Role should indicate already exists"
    ).is_equal_to(RoleManagementReason.ROLE_ALREADY_EXISTS)


def test_get_role_by_id(db_session: Session):
    """Test retrieving a role by its ID."""
    name = "Intern"
    description = "Intern role"
    created_role = RoleService.create_role(
        db=db_session, name=name, description=description
    )
    retrieved_role = RoleService.get_role_by_id(
        db=db_session, role_id=created_role.id
    )
    assert_that(retrieved_role).described_as(
        "Role should not be None"
    ).is_not_none()
    assert_that(retrieved_role.id).described_as(
        "Role ID should match"
    ).is_equal_to(created_role.id)
    assert_that(retrieved_role.name).described_as(
        "Role name should match"
    ).is_equal_to(name)
    assert_that(retrieved_role.description).described_as(
        "Role description should match"
    ).is_equal_to(description)


def test_get_nonexistent_role(db_session: Session):
    """Test retrieving a role that does not exist."""
    role = RoleService.get_role_by_id(
        db=db_session, role_id=9999  # Assuming this ID does not exist
    )
    assert_that(role).described_as(
        "Role should indicate not found"
    ).is_equal_to(RoleManagementReason.ROLE_NOT_FOUND)


def test_delete_role(db_session: Session):
    """Test deleting an existing role."""
    created_role = RoleService.create_role(
        db=db_session,
        name="TempRole",
        description="Temporary role for deletion",
    )
    delete_result = RoleService.delete_role(
        db=db_session, role_id=created_role.id
    )
    assert_that(delete_result).described_as(
        "Delete result should be True"
    ).is_true()
    # Verify the role is deleted
    role_after_deletion = RoleService.get_role_by_id(
        db=db_session, role_id=created_role.id
    )
    assert_that(role_after_deletion).described_as(
        "Role should indicate not found after deletion"
    ).is_equal_to(RoleManagementReason.ROLE_NOT_FOUND)


def test_delete_nonexistent_role(db_session: Session):
    """Test deleting a role that does not exist."""
    delete_result = RoleService.delete_role(
        db=db_session, role_id=8888  # Assuming this ID does not exist
    )
    assert_that(delete_result).described_as(
        "Delete result should indicate not found"
    ).is_equal_to(RoleManagementReason.ROLE_NOT_FOUND)


def test_list_roles(db_session: Session):
    """Test listing all roles with pagination."""
    # set offset value
    prev_roles = RoleService.list_roles(db=db_session, limit=1000, offset=0)
    prev_count = len(prev_roles)

    # Create multiple roles
    for i in range(5):
        RoleService.create_role(
            db=db_session,
            name=f"Role{i}",
            description=f"Description for Role{i}",
        )
    roles = RoleService.list_roles(db=db_session, limit=3, offset=prev_count)
    assert_that(roles).described_as(
        "Roles list should not be None"
    ).is_not_none()
    assert_that(len(roles)).described_as(
        "Roles list length should be 3"
    ).is_equal_to(3)
    assert_that(roles[0].name).described_as(
        "First role name should be Role0"
    ).is_equal_to("Role0")
    assert_that(roles[1].name).described_as(
        "Second role name should be Role1"
    ).is_equal_to("Role1")
    assert_that(roles[2].name).described_as(
        "Third role name should be Role2"
    ).is_equal_to("Role2")


def test_list_roles_with_exceeding_limit(db_session: Session):
    """Test listing roles with a limit exceeding total roles."""
    # Set offset value
    prev_roles = RoleService.list_roles(db=db_session, limit=1000, offset=0)
    prev_count = len(prev_roles)

    # Create multiple roles
    for i in range(3):
        RoleService.create_role(
            db=db_session,
            name=f"RoleExceed{i}",
            description=f"Description for RoleExceed{i}",
        )

    exceeding_limit = 10 + prev_count
    roles = RoleService.list_roles(
        db=db_session, limit=exceeding_limit, offset=0
    )
    assert_that(roles).described_as(
        "Roles list should not be None"
    ).is_not_none()
    assert_that(len(roles)).described_as(
        "Roles list length should be 3"
    ).is_equal_to(3 + prev_count)


def test_list_roles_with_offset_exceeding_total(db_session: Session):
    """Test listing roles with an offset exceeding total roles."""
    # Create multiple roles
    for i in range(4):
        RoleService.create_role(
            db=db_session,
            name=f"RoleOffset{i}",
            description=f"Description for RoleOffset{i}",
        )
    roles = RoleService.list_roles(db=db_session, limit=2, offset=100)
    assert_that(roles).described_as(
        "Roles list should not be None"
    ).is_not_none()
    assert_that(len(roles)).described_as(
        "Roles list length should be 0"
    ).is_equal_to(0)


def test_list_roles_with_zero_limit(db_session: Session):
    """Test listing roles with a zero limit."""
    # Create multiple roles
    for i in range(3):
        RoleService.create_role(
            db=db_session,
            name=f"RoleZeroLimit{i}",
            description=f"Description for RoleZeroLimit{i}",
        )
    roles = RoleService.list_roles(db=db_session, limit=0, offset=0)
    assert_that(roles).described_as(
        "Roles list should not be None"
    ).is_not_none()
    assert_that(len(roles)).described_as(
        "Roles list length should be 0"
    ).is_equal_to(0)


def test_list_roles_with_negative_offset(db_session: Session):
    """Test listing roles with a negative offset."""
    # Create multiple roles
    for i in range(3):
        RoleService.create_role(
            db=db_session,
            name=f"RoleNegativeOffset{i}",
            description=f"Description for RoleNegativeOffset{i}",
        )
    roles = RoleService.list_roles(db=db_session, limit=2, offset=-1)
    assert_that(roles).described_as(
        "Roles list should not be None"
    ).is_not_none()
    assert_that(len(roles)).described_as(
        "Roles list length should be 2"
    ).is_equal_to(2)


def test_list_roles_with_negative_limit(db_session: Session):
    """Test listing roles with a negative limit."""
    # Create multiple roles
    for i in range(3):
        RoleService.create_role(
            db=db_session,
            name=f"RoleNegativeLimit{i}",
            description=f"Description for RoleNegativeLimit{i}",
        )
    roles = RoleService.list_roles(db=db_session, limit=-2, offset=0)
    assert_that(roles).described_as(
        "Roles list should not be None"
    ).is_not_none()
    assert_that(len(roles)).described_as(
        "Roles list length should be 0"
    ).is_equal_to(0)


def test_role_deletion_which_is_being_used_by_user(db_session: Session):
    """Test role deletion, if its being used by a user; should fail"""
    role_payload = build_role_payload()
    role_resp = RoleService.create_role(
        db=db_session,
        name=role_payload["name"],
        description=role_payload["description"],
    )

    assert_that(role_resp).described_as(
        "Role resp should be instance of Role"
    ).is_instance_of(Role)
    assert_that(role_payload["name"]).described_as(
        "Role name should be same as payload"
    ).is_equal_to(role_resp.name)

    # create user using the role
    user_payload = build_user_payload(role_id=role_resp.id)
    user_resp = UserService.create_user(
        db=db_session,
        name=user_payload["name"],
        email=user_payload["email"],
        role_id=user_payload["role_id"],
        status=user_payload["status"],
    )
    assert_that(user_resp).described_as(
        "user resp should be an instance of User"
    ).is_instance_of(User)

    # delete role
    result = RoleService.delete_role(db=db_session, role_id=role_resp.id)
    assert_that(RoleManagementReason.ROLE_IS_BEING_USED).described_as(
        "Role deletion should give error as Role is being used"
    ).is_equal_to(result)


def test_role_deletion_which_is_linked_to_door(
    db_session: Session, role_and_door_factory
):
    """Test role deletion, if its linked to a door; should fail"""
    roles, doors = role_and_door_factory(roles=1, doors=1)

    # create role door mapping
    RoleDoorMappingService.assign_door_to_role(
        db=db_session, role_id=roles[0].id, door_id=doors[0].id
    )

    # delete role
    result = RoleService.delete_role(db=db_session, role_id=roles[0].id)
    assert_that(result).described_as(
        "Role deletion should pass even if the Role is linked to a door"
    ).is_true()
