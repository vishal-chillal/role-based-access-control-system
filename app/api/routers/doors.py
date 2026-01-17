"""
API router for door-related endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.api.deps import get_db_session
from app.services.door_service import DoorService
from app.schemas.door import DoorCreate, DoorResponse
from app.api.http_status_mapper import DOOR_REASON_TO_HTTP_STATUS

router = APIRouter(
    prefix="/doors",
    tags=["Doors"],
)
@router.post("/", response_model=DoorResponse,
              status_code=status.HTTP_201_CREATED,
             responses={
                 status.HTTP_409_CONFLICT: {
                     "description": "Door already exists"
                    }
                }
            )
def create_door(
    payload: DoorCreate,
    db: Session = Depends(get_db_session)
) -> DoorResponse:
    """
    Endpoint to create a new door.

    Args:
        payload (DoorCreate): The door creation request payload.
        db (Session): Database session dependency.

    Returns:
        DoorResponse: The created door response.
    """
    door = DoorService.create_door(
        db=db,
        name=payload.name,
        floor=payload.floor,
        is_restricted=payload.is_restricted
    )
    if isinstance(door, str):
        status_code = DOOR_REASON_TO_HTTP_STATUS.get(door)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": door}
        )
    return door

@router.get("/{door_id}", response_model=DoorResponse,
            responses={status.HTTP_404_NOT_FOUND: {
                "description": "Door not found"
                }
            })
def get_door(
    door_id: int,
    db: Session = Depends(get_db_session)
) -> DoorResponse:
    """
    Endpoint to retrieve a door by its ID.

    Args:
        door_id (int): ID of the door to retrieve.
        db (Session): Database session dependency.

    Returns:
        DoorResponse: The retrieved door response.
    """
    door = DoorService.get_door_by_id(
        db=db,
        door_id=door_id
    )
    if isinstance(door, str):
        status_code = DOOR_REASON_TO_HTTP_STATUS.get(door)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": door}
        )
    return door

@router.delete("/{door_id}", status_code=status.HTTP_204_NO_CONTENT,
                responses={status.HTTP_404_NOT_FOUND: {
                    "description": "Door not found"
                    }
                })
def delete_door(
    door_id: int,
    db: Session = Depends(get_db_session)
) -> None:
    """
    Endpoint to delete a door by its ID.

    Args:
        door_id (int): ID of the door to delete.
        db (Session): Database session dependency.

    Raises:
        HTTPException: If the door is not found.
    """
    result = DoorService.delete_door(
        db=db,
        door_id=door_id
    )
    if isinstance(result, str):
        status_code = DOOR_REASON_TO_HTTP_STATUS.get(result)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": result}
        )
    return None

@router.get("/", response_model=list[DoorResponse])
def list_doors(
    db: Session = Depends(get_db_session),
    limit: int = Query(10, ge=0, le=100),
    offset: int = Query(0, ge=0)
) -> list[DoorResponse]:
    """
    Endpoint to list all doors.

    Args:
        db (Session): Database session dependency.
        limit (int): Maximum number of doors to return.
        offset (int): Number of doors to skip before starting to collect the result set.

    Returns:
        list[DoorResponse]: List of all doors.
    """
    return DoorService.list_doors(
        db=db,
        limit=limit,
        offset=offset
    )
