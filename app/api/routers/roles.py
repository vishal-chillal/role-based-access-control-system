"""
API router for role management endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.services.role_service import RoleService
from app.schemas.role import RoleCreate, RoleResponse
from app.api.http_status_mapper import ROLE_REASON_TO_HTTP_STATUS

router = APIRouter(
    prefix="/roles",
    tags=["Roles"],
)

@router.post("/", response_model=RoleResponse, 
             status_code=status.HTTP_201_CREATED,
             responses={
                 status.HTTP_409_CONFLICT: {
                     "description": "Role already exists"
                    }
                })
def create_role(
    payload: RoleCreate,
    db: Session = Depends(get_db_session)
) -> RoleResponse:
    """
    Endpoint to create a new role.

    Args:
        payload (RoleCreate): The role creation request payload.
        db (Session): Database session dependency.

    Returns:
        RoleResponse: The created role response.
    """

    role = RoleService.create_role(
        db=db,
        name=payload.name,
        description=payload.description
    )
    if isinstance(role, str):
        status_code = ROLE_REASON_TO_HTTP_STATUS.get(role)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": role}
        )
    return role
    
@router.get("/{role_id}", response_model=RoleResponse, 
            responses={
                status.HTTP_404_NOT_FOUND: {
                    "description": "Role not found"}
                })
def get_role(
    role_id: int,
    db: Session = Depends(get_db_session)
) -> RoleResponse:
    """
    Endpoint to retrieve a role by its ID.

    Args:
        role_id (int): ID of the role to retrieve.
        db (Session): Database session dependency.

    Returns:
        RoleResponse: The retrieved role response.

    Raises:
        HTTPException: If the role is not found.
    """
    role = RoleService.get_role_by_id(db=db, role_id=role_id)
    if isinstance(role, str):
        status_code = ROLE_REASON_TO_HTTP_STATUS.get(role)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": role}
        )
    return role


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT,
               responses={
                   status.HTTP_404_NOT_FOUND: {
                       "description": "Role not found"
                       }
                    })
def delete_role(
    role_id: int,
    db: Session = Depends(get_db_session)
) -> None:
    """
    Endpoint to delete a role by its ID.

    Args:
        role_id (int): ID of the role to delete.
        db (Session): Database session dependency.

    Raises:
        HTTPException: If the role is not found.
    """
    result = RoleService.delete_role(db=db, role_id=role_id)
    if isinstance(result, str):
        status_code = ROLE_REASON_TO_HTTP_STATUS.get(result)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": result}
        )
    return None

@router.get("/", response_model=list[RoleResponse])
def list_roles(
    limit: int = Query(10, ge=0),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session)
) -> list[RoleResponse]:
    """
    Endpoint to list all roles.

    Args:
        limit (int): Maximum number of roles to return.
        offset (int): Number of roles to skip before starting to collect the result set.
        db (Session): Database session dependency.

    Returns:
        list[RoleResponse]: List of all roles.
    """
    return RoleService.list_roles(db=db, limit=limit, offset=offset)
