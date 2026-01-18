"""
Unit tests for RoleDoorMappingService in role_door_service.py
- Assigning doors to roles.
- Revoking doors from roles.
- Listing doors for a role.
- Assigning duplicate mappings.
- Handling non-existent roles or doors.
- Handling non-existent mappings.
- Revoking missing mappings.
"""

from sqlalchemy.orm import Session
from app.services.door_service import DoorService
from app.services.role_service import RoleService
from app.services.role_door_service import RoleDoorMappingService
from app.core.constants import (
    RoleDoorMappingReason,
    RoleManagementReason,
    DoorManagementReason
)
from app.models.role_door_access import RoleDoorAccess
from assertpy import assert_that


def test_assign_door_to_role(db_session: Session, role_and_door_factory):
    """Test assigning a door to a role."""
    roles, doors = role_and_door_factory(
        roles=1, doors=1, prefix= "test_assign_")
    role_id = roles[0].id
    door_id = doors[0].id

    mapping = RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )

    assert_that(mapping).described_as(
        "Mapping should not be None").is_not_none()
    assert_that(mapping).described_as("String should be").is_equal_to(
        RoleDoorMappingReason.MAPPING_GRANTED)

    
def test_assign_existing_mapping(db_session: Session, role_and_door_factory):
    """Test assigning a door to a role when the mapping already exists."""
    roles, doors = role_and_door_factory(
        roles=1, doors=1, prefix= "test_assign_existing_")
    role_id = roles[0].id
    door_id = doors[0].id

    # First assignment should succeed
    mapping1 = RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )
    assert_that(mapping1).described_as(
        "First assignment should return MAPPING_GRANTED").is_equal_to(
            RoleDoorMappingReason.MAPPING_GRANTED)

    # Second assignment should fail
    mapping2 = RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )
    assert_that(mapping2).described_as(
        "Second assignment should return MAPPING_ALREADY_EXISTS").is_equal_to(
            RoleDoorMappingReason.MAPPING_ALREADY_EXISTS)
        
def test_assign_door_to_nonexistent_role(
    db_session: Session, role_and_door_factory):
    """
    Test assigning a door to a non-existent role.
    """
    _, doors = role_and_door_factory(
        doors=1, prefix="test_assign_nonexistent_role_")
    door_id = doors[0].id
    nonexistent_role_id = 9999

    result = RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=nonexistent_role_id,
        door_id=door_id
    )

    assert_that(result).described_as(
        "Assignment to non-existent role should return ROLE_NOT_FOUND"
        ).is_equal_to(RoleManagementReason.ROLE_NOT_FOUND)

def test_revoke_door_from_role(db_session: Session, role_and_door_factory):
    """Test revoking a door from a role."""
    roles, doors = role_and_door_factory(
        roles=1, doors=1, prefix="test_revoke_")
    role_id = roles[0].id
    door_id = doors[0].id

    # First, assign the door to the role
    mapping = RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )
    assert_that(mapping).described_as(
        "Assignment should return MAPPING_GRANTED"
        ).is_equal_to(RoleDoorMappingReason.MAPPING_GRANTED)


    # Now, revoke the door from the role
    result = RoleDoorMappingService.revoke_door_from_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )

    assert_that(result).described_as(
        "Revocation should return MAPPING_REVOKED"
        ).is_equal_to(RoleDoorMappingReason.MAPPING_REVOKED)
    
def test_revoke_nonexistent_mapping(db_session: Session, role_and_door_factory):
    """
    Test revoking a door from a role when the mapping does not exist.
    """
    roles, doors = role_and_door_factory(
        roles=1, doors=1, prefix="test_revoke_nonexistent_")
    role_id = roles[0].id
    door_id = doors[0].id

    # revoke without assigning first
    result = RoleDoorMappingService.revoke_door_from_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )

    assert_that(result).described_as(
        "Revocation of non-existent mapping should return MAPPING_NOT_FOUND"
        ).is_equal_to(RoleDoorMappingReason.MAPPING_NOT_FOUND)
    
def test_revoke_door_from_nonexistent_role(
    db_session: Session, role_and_door_factory):
    """
    Test revoking a door from a non-existent role.
    """
    _, doors = role_and_door_factory(doors=1, prefix="test_revoke_nonexistent_")
    door_id = doors[0].id
    nonexistent_role_id = 8888

    result = RoleDoorMappingService.revoke_door_from_role(
        db=db_session,
        role_id=nonexistent_role_id,
        door_id=door_id
    )

    assert_that(result).described_as(
        "Revocation from non-existent role should return ROLE_NOT_FOUND"
        ).is_equal_to(RoleManagementReason.ROLE_NOT_FOUND)
    
def test_list_doors_for_role(db_session: Session, role_and_door_factory):
    """Test listing doors assigned to a role."""
    roles, doors = role_and_door_factory(
        roles=1, doors=2, prefix="test_list_doors_")
    role_id = roles[0].id
    door_id = doors[0].id

    # Assign the door to the role
    RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=door_id
    )
    
    RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=doors[1].id
    )
    
    # List doors for the role
    listed_doors = RoleDoorMappingService.list_doors_for_role(
        db=db_session,
        role_id=role_id
    )

    assert_that(listed_doors).described_as(
        "Doors list should not be None").is_not_none()
    assert_that(len(listed_doors)).described_as(
        "Doors list should contain two doors").is_equal_to(2)
    assert_that(
        {door.door_id for door in listed_doors}
    ).described_as(
        f"Listed door IDs for role id {role_id} should match assigned door IDs"
    ).contains(door_id, doors[1].id)

def test_assign_nonexistent_door_to_role(
    db_session: Session, role_and_door_factory):
    """
    Test assigning a non-existent door to a role.
    """
    roles, _ = role_and_door_factory(roles=1, prefix="test_assign_nonexistent_")
    role_id = roles[0].id
    nonexistent_door_id = 7777

    result = RoleDoorMappingService.assign_door_to_role(
        db=db_session,
        role_id=role_id,
        door_id=nonexistent_door_id
    )

    assert_that(result).described_as(
        "Assignment of non-existent door should return DOOR_NOT_FOUND"
        ).is_equal_to(DoorManagementReason.DOOR_NOT_FOUND)
    