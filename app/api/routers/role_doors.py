"""
API router for role-door mapping operations.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.api.http_status_mapper import ROLE_DOOR_MAPPING_REASON_TO_HTTP_STATUS
from app.core.constants import RoleDoorMappingReason
from app.schemas.door import DoorResponse
from app.services.role_door_service import RoleDoorMappingService

router = APIRouter(
    prefix="/roles",
    tags=["Role-Door Mappings"],
)


@router.post(
    "/{role_id}/doors/{door_id}",
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Role or Door not found"},
        status.HTTP_409_CONFLICT: {"description": "Mapping already exists"},
    },
)
def assign_door_to_role(
    role_id: int, door_id: int, db: Session = Depends(get_db_session)
) -> str:
    """
    Endpoint to assign a door to a role.

    Args:
        role_id (int): ID of the role.
        door_id (int): ID of the door.
        db (Session): Database session dependency.

    """

    resp = RoleDoorMappingService.assign_door_to_role(
        db=db, role_id=role_id, door_id=door_id
    )
    if resp != RoleDoorMappingReason.MAPPING_GRANTED:
        status_code = ROLE_DOOR_MAPPING_REASON_TO_HTTP_STATUS[resp]
        raise HTTPException(status_code=status_code, detail={"reason": resp})
    return resp


@router.delete(
    "/{role_id}/doors/{door_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Mapping not found"}},
)
def revoke_door_from_role(
    role_id: int, door_id: int, db: Session = Depends(get_db_session)
) -> None:
    """
    Endpoint to remove a door from a role.

    Args:
        role_id (int): ID of the role.
        door_id (int): ID of the door.
        db (Session): Database session dependency.

    """

    result = RoleDoorMappingService.revoke_door_from_role(
        db=db, role_id=role_id, door_id=door_id
    )
    if result != RoleDoorMappingReason.MAPPING_REVOKED:
        status_code = ROLE_DOOR_MAPPING_REASON_TO_HTTP_STATUS[result]
        raise HTTPException(status_code=status_code, detail={"reason": result})

    return None


@router.get(
    "/{role_id}/doors",
    response_model=list[DoorResponse],
    status_code=status.HTTP_200_OK,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Role not found"}},
)
def list_doors_for_role(
    role_id: int, db: Session = Depends(get_db_session)
) -> list[DoorResponse]:
    """
    Endpoint to list all doors assigned to a role.

    Args:
        role_id (int): ID of the role.
        db (Session): Database session dependency.

    Returns:
        list[Door]: List of doors assigned to the role.
    """

    door_list = RoleDoorMappingService.list_doors_for_role(
        db=db, role_id=role_id
    )
    if isinstance(door_list, str):
        status_code = ROLE_DOOR_MAPPING_REASON_TO_HTTP_STATUS[door_list]
        raise HTTPException(
            status_code=status_code, detail={"reason": door_list}
        )
    return [DoorResponse.model_validate(door) for door in door_list]
