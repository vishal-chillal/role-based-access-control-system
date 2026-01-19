"""
API router for user management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db_session
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserResponse, UserUpdateStatus
from app.core.constants import (
    UserManagementReason,
    RoleManagementReason
)
from app.api.http_status_mapper import USER_REASON_TO_HTTP_STATUS

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.post("/", response_model=UserResponse,
             status_code=status.HTTP_201_CREATED,
             responses={
                 status.HTTP_409_CONFLICT: {
                    "description": "User already exists"
                    },
                 status.HTTP_404_NOT_FOUND: {
                    "description": "Role not found"
                    },
                    status.HTTP_400_BAD_REQUEST: {
                    "description": "Invalid user status"
                    }
                })
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db_session)
) -> UserResponse:
    """
    Endpoint to create a new user.

    Args:
        payload (UserCreate): The user creation request payload.
        db (Session): Database session dependency.

    Returns:
        UserResponse: The created user response.
    """

    user = UserService.create_user(
        db=db,
        user_data=payload
    )
    if isinstance(user, str):
        status_code = USER_REASON_TO_HTTP_STATUS.get(user)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": user}
        )
        
    return user

@router.get("/{user_id}", response_model=UserResponse,
            responses={
                status.HTTP_404_NOT_FOUND: {
                    "description": "User not found"}
                })
def get_user(
    user_id: int,
    db: Session = Depends(get_db_session)
) -> UserResponse:
    """
    Endpoint to retrieve a user by their ID.

    Args:
        user_id (int): ID of the user to retrieve.
        db (Session): Database session dependency.

    Returns:
        UserResponse: The retrieved user response.
    """

    user = UserService.get_user_by_id(
        db=db,
        user_id=user_id
    )
    if isinstance(user, str):
        status_code = USER_REASON_TO_HTTP_STATUS.get(user)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": user}
        )
    return user

@router.get("/", response_model=list[UserResponse])
def list_users(
    limit: int = Query(10, ge=1,),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session)
) -> list[UserResponse]:
    """
    Endpoint to list users with pagination.

    Args:
        limit (int): Maximum number of users to return.
        offset (int): Number of users to skip.
        db (Session): Database session dependency.

    Returns:
        list[UserResponse]: List of users.
    """

    users = UserService.list_users(
        db=db,
        limit=limit,
        offset=offset
    )
    return users

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT,
                responses={
                    status.HTTP_404_NOT_FOUND: {
                        "description": "User not found"
                    }
                })
def delete_user(
    user_id: int,
    db: Session = Depends(get_db_session)
) -> None:
    """
    Endpoint to delete a user by their ID.

    Args:
        user_id (int): ID of the user to delete.
        db (Session): Database session dependency.

    Raises:
        HTTPException: If the user is not found.
    """

    result = UserService.delete_user(
        db=db,
        user_id=user_id
    )
    if isinstance(result, str):
        status_code = USER_REASON_TO_HTTP_STATUS.get(result)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": result}
        )
    return result

@router.delete("/{user_id}/status", status_code=status.HTTP_204_NO_CONTENT,
                responses={
                    status.HTTP_404_NOT_FOUND: {
                        "description": "User not found"
                    }
                })
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db_session)) -> None:
    """
    Endpoint to deactivate a user by their ID.
    Args:
        user_id (int): ID of the user to deactivate.
        db (Session): Database session dependency.
    Raises:
        HTTPException: If the user is not found or already deactivated.
    """
    result = UserService.delete_user(
        db=db,
        user_id=user_id
    )
    if isinstance(result, str):
        status_code = USER_REASON_TO_HTTP_STATUS.get(result)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": result}
        )
    return result

@router.patch("/{user_id}/status", response_model=UserResponse,
              responses={
                  status.HTTP_404_NOT_FOUND: {
                      "description": "User not found"
                  },
                  status.HTTP_400_BAD_REQUEST: {
                      "description": "Invalid user status"
                  }
              })
def update_user_status(
    user_id: int,
    payload: UserUpdateStatus,
    db: Session = Depends(get_db_session)
) -> UserResponse:
    """
    Endpoint to update a user's status.

    Args:
        user_id (int): ID of the user to update.
        payload (UserUpdateStatus): The status update request payload.
        db (Session): Database session dependency.

    Returns:
        UserResponse: The updated user response.
    """

    user = UserService.update_user_status(
        db=db,
        user_id=user_id,
        status_data=payload
    )
    if isinstance(user, str):
        status_code = USER_REASON_TO_HTTP_STATUS.get(user)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": user}
        )
    return user
    
