"""
Unit tests for DoorService functionalities.
- Creating doors.
- Retrieving doors by ID.
- Deleting doors.
- Handling door already exists scenarios.
- Handling door not found scenarios.
"""

from assertpy import assert_that
from sqlalchemy.orm import Session

from app.core.constants import DoorManagementReason
from app.models.door import Door
from app.services.door_service import DoorService
from app.services.role_door_service import RoleDoorMappingService


def test_create_door(db_session: Session):
    """Test creating a new door."""
    name = "Back Entrance"
    floor = 2
    is_restricted = True

    door = DoorService.create_door(
        db=db_session, name=name, floor=floor, is_restricted=is_restricted
    )

    assert_that(door).described_as(
        "Created door should be an instance of Door"
    ).is_instance_of(Door)
    assert_that(door.name).described_as("Door name should match").is_equal_to(
        name
    )
    assert_that(door.floor).described_as("Door floor should match").is_equal_to(
        floor
    )
    assert_that(door.is_restricted).described_as(
        "Door is_restricted should match"
    ).is_equal_to(is_restricted)


def test_create_existing_door(db_session: Session):
    """Test creating a door that already exists."""
    name = "Side Entrance"
    floor = 1

    # First creation should succeed
    door1 = DoorService.create_door(db=db_session, name=name, floor=floor)
    assert_that(door1).described_as(
        "First door creation should succeed"
    ).is_instance_of(Door)

    # Second creation with the same name should fail
    door2 = DoorService.create_door(db=db_session, name=name, floor=floor)
    assert_that(door2).described_as(
        "Second door creation should return DOOR_ALREADY_EXISTS"
    ).is_equal_to(DoorManagementReason.DOOR_ALREADY_EXISTS)


def test_get_door_by_id(db_session: Session):
    """Test retrieving a door by its ID."""
    name = "Front Entrance"
    floor = 0

    # Create a door to retrieve
    created_door = DoorService.create_door(
        db=db_session, name=name, floor=floor
    )
    assert_that(created_door).described_as(
        "Door creation for retrieval test should succeed"
    ).is_instance_of(Door)

    # Retrieve the door by ID
    retrieved_door = DoorService.get_door_by_id(
        db=db_session, door_id=created_door.id
    )
    assert_that(retrieved_door).described_as(
        "Retrieved door should not be None"
    ).is_not_none()
    assert_that(retrieved_door).described_as(
        "Retrieved door should be an instance of Door"
    ).is_instance_of(Door)
    assert_that(retrieved_door.id).described_as(
        "Retrieved door ID should match"
    ).is_equal_to(created_door.id)
    assert_that(retrieved_door.name).described_as(
        "Retrieved door name should match"
    ).is_equal_to(name)
    assert_that(retrieved_door.floor).described_as(
        "Retrieved door floor should match"
    ).is_equal_to(floor)
    assert_that(retrieved_door.is_restricted).described_as(
        "Retrieved door is_restricted should match"
    ).is_equal_to(False)


def test_get_nonexistent_door_by_id(db_session: Session):
    """Test retrieving a door that does not exist."""
    non_existent_door_id = 9999

    door = DoorService.get_door_by_id(
        db=db_session, door_id=non_existent_door_id
    )
    assert_that(door).described_as(
        "Retrieving non-existent door should return DOOR_NOT_FOUND"
    ).is_equal_to(DoorManagementReason.DOOR_NOT_FOUND)


def test_delete_door(db_session: Session):
    """Test deleting a door by its ID."""
    name = "Garage Entrance"
    floor = -1

    # Create a door to delete
    created_door = DoorService.create_door(
        db=db_session, name=name, floor=floor
    )
    assert_that(created_door).described_as(
        "Door creation for deletion test should succeed"
    ).is_instance_of(Door)

    # Delete the door
    delete_result = DoorService.delete_door(
        db=db_session, door_id=created_door.id
    )
    assert_that(delete_result).described_as(
        "Door deletion should return True"
    ).is_true()

    # Verify the door has been deleted
    door_after_deletion = DoorService.get_door_by_id(
        db=db_session, door_id=created_door.id
    )
    assert_that(door_after_deletion).described_as(
        "Retrieving deleted door should return DOOR_NOT_FOUND"
    ).is_equal_to(DoorManagementReason.DOOR_NOT_FOUND)


def test_delete_door_which_is_linked_to_role(
    db_session: Session, role_and_door_factory
):
    """Test deleting a door by its ID which is linked to a role."""
    roles, doors = role_and_door_factory(roles=1, doors=1)

    role_id = roles[0].id
    door_id = doors[0].id

    # map role to dor
    RoleDoorMappingService.assign_door_to_role(
        db=db_session, role_id=role_id, door_id=door_id
    )

    # check door count linked to the role
    resp = RoleDoorMappingService.list_doors_for_role(
        db=db_session, role_id=role_id
    )

    # Delete the door
    delete_result = DoorService.delete_door(db=db_session, door_id=door_id)
    assert_that(delete_result).described_as(
        "Door deletion should return True"
    ).is_true()

    # check door count linked to the role
    resp2 = RoleDoorMappingService.list_doors_for_role(
        db=db_session, role_id=role_id
    )

    assert_that(len(resp) - 1).is_equal_to(len(resp2))

    # Verify the door has been deleted
    door_after_deletion = DoorService.get_door_by_id(
        db=db_session, door_id=door_id
    )
    assert_that(door_after_deletion).described_as(
        "Retrieving deleted door should return DOOR_NOT_FOUND"
    ).is_equal_to(DoorManagementReason.DOOR_NOT_FOUND)


def test_delete_nonexistent_door(db_session: Session):
    """Test deleting a door that does not exist."""
    non_existent_door_id = 8888

    delete_result = DoorService.delete_door(
        db=db_session, door_id=non_existent_door_id
    )
    assert_that(delete_result).described_as(
        "Deleting non-existent door should return DOOR_NOT_FOUND"
    ).is_equal_to(DoorManagementReason.DOOR_NOT_FOUND)


def test_list_doors(db_session: Session):
    """Test listing all doors."""
    # set offset value
    prev_doors = DoorService.list_doors(db=db_session)
    initial_count = len(prev_doors)

    # Create multiple doors
    door_names = ["Door A", "Door B", "Door C"]
    for i, name in enumerate(door_names):
        DoorService.create_door(db=db_session, name=name, floor=i)

    # List all doors
    doors = DoorService.list_doors(
        db=db_session, limit=len(door_names), offset=initial_count
    )
    assert_that(doors).described_as(
        "List of doors should not be empty"
    ).is_not_empty()

    assert_that(len(doors)).described_as(
        "Number of listed doors should match created doors"
    ).is_equal_to(len(door_names))
    listed_door_names = [door.name for door in doors]
    for name in door_names:
        assert_that(listed_door_names).described_as(
            f"Listed doors should contain {name}"
        ).contains(name)


def test_list_doors_with_exceeding_limit(db_session: Session):
    """Test listing doors with a limit exceeding the total number of doors."""
    # previous doors count
    prev_doors = DoorService.list_doors(db=db_session)
    prev_count = len(prev_doors)

    # Create a few doors
    door_names = ["Door X", "Door Y"]
    for i, name in enumerate(door_names):
        DoorService.create_door(db=db_session, name=name, floor=i)

    # List doors with a high limit
    doors = DoorService.list_doors(db=db_session, limit=100, offset=0)
    assert_that(doors).described_as(
        "List of doors should not be empty"
    ).is_not_empty()
    assert_that(len(doors)).described_as(
        "Number of listed doors should be at least the created doors"
    ).is_greater_than_or_equal_to(len(door_names) + prev_count)


def test_list_doors_with_exceeding_offset(db_session: Session):
    """Test listing doors with an offset exceeding the total number of doors."""
    # Create a few doors
    door_names = ["Door M", "Door N"]
    for i, name in enumerate(door_names):
        DoorService.create_door(db=db_session, name=name, floor=i)

    # List doors with an exceeding offset
    doors = DoorService.list_doors(db=db_session, limit=5, offset=1000)
    assert_that(doors).described_as(
        "List of doors with exceeding offset should be empty"
    ).is_empty()


def test_list_doors_with_zero_limit(db_session: Session):
    """Test listing doors with a zero limit."""
    # Create a few doors
    door_names = ["Door O", "Door P"]
    for i, name in enumerate(door_names):
        DoorService.create_door(db=db_session, name=name, floor=i)

    # List doors with a zero limit
    doors = DoorService.list_doors(db=db_session, limit=0, offset=0)
    assert_that(doors).described_as(
        "List of doors with zero limit should be empty"
    ).is_empty()


def test_list_doors_with_negative_offset(db_session: Session):
    """Test listing doors with a negative offset."""
    # Create a few doors
    door_names = ["Door Q", "Door R"]
    for i, name in enumerate(door_names):
        DoorService.create_door(db=db_session, name=name, floor=i)

    # List doors with a negative offset
    doors = DoorService.list_doors(db=db_session, limit=3, offset=-10)
    assert_that(doors).described_as(
        "List of doors should not be empty"
    ).is_not_empty()
    assert_that(len(doors)).described_as(
        "Number of listed doors should match created doors"
    ).is_greater_than_or_equal_to(3)


def test_list_doors_with_negative_limit(db_session: Session):
    """Test listing doors with a negative limit."""
    # Create a few doors
    door_names = ["Door S", "Door T"]
    for i, name in enumerate(door_names):
        DoorService.create_door(db=db_session, name=name, floor=i)

    # List doors with a negative limit
    doors = DoorService.list_doors(db=db_session, limit=-5, offset=0)
    assert_that(doors).described_as(
        "List of doors should not be none"
    ).is_not_none()
    assert_that(len(doors)).described_as(
        "Number of listed doors should be 0 when negative limit is given"
    ).is_equal_to(0)
