"""
API router for access card management endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.services.access_card_service import AccessCardService
from app.schemas.access_card import(
     AccessCardCreate, AccessCardResponse, AccessCardStatusUpdate
)
from app.api.http_status_mapper import ACCESS_CARD_TO_HTTPS_STATUS

router = APIRouter(
    prefix="/access-cards",
    tags=["AccessCards"],
)

@router.post("/", response_model=AccessCardResponse, 
             status_code=status.HTTP_201_CREATED,
             responses={
                 status.HTTP_409_CONFLICT: {
                     "description": "Card already exists"
                    },
                 status.HTTP_404_NOT_FOUND:{
                     "description": "User not found"
                 },
                 status.HTTP_400_BAD_REQUEST:{
                     "description": "Invalid user state"
                 }
                })
def create_access_card(
    payload: AccessCardCreate,
    db: Session = Depends(get_db_session)
) -> AccessCardResponse:
    """
    Endpoint to create a new access card.

    Args:
        payload (AccessCardCreate): The access card creation request payload.
        db (Session): Database session dependency.

    Returns:
        AccessCardResponse: The created access card response.
    """

    access_card = AccessCardService.create_access_card(
        db=db,
        card_uid=payload.card_uid,
        user_id=payload.user_id,
        is_active=payload.is_active
    )
    if isinstance(access_card, str):
        status_code = ACCESS_CARD_TO_HTTPS_STATUS.get(access_card)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": access_card}
        )
    return access_card
    
@router.get("/{access_card_id}",
            status_code=status.HTTP_200_OK,
            response_model=AccessCardResponse, 
            responses={
                status.HTTP_404_NOT_FOUND: {
                    "description": "Card not found"}
            })
def get_access_card(
    access_card_id: int,
    db: Session = Depends(get_db_session)
) -> AccessCardResponse:
    """
    Endpoint to retrieve an access card by its ID.

    Args:
        access_card_id (int): ID of the access card to retrieve.
        db (Session): Database session dependency.

    Returns:
        AccessCardResponse: The retrieved access card response.

    Raises:
        HTTPException: If the access card is not found.
    """
    access_card = AccessCardService.get_access_card_by_id(
        db=db, access_card_id=access_card_id)
    if isinstance(access_card, str):
        status_code = ACCESS_CARD_TO_HTTPS_STATUS.get(access_card)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": access_card}
        )
    return access_card


@router.delete("/{access_card_id}", status_code=status.HTTP_204_NO_CONTENT,
               responses={
                   status.HTTP_404_NOT_FOUND: {
                       "description": "Card not found"
                       }
                    })
def delete_access_card(
    access_card_id: int,
    db: Session = Depends(get_db_session)
) -> None:
    """
    Endpoint to delete an access card by its ID.

    Args:
        access_card_id (int): ID of the access card to delete.
        db (Session): Database session dependency.

    Raises:
        HTTPException: If the access card is not found.
    """
    result = AccessCardService.delete_access_card(
        db=db, access_card_id=access_card_id)
    if isinstance(result, str):
        status_code = ACCESS_CARD_TO_HTTPS_STATUS.get(result)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": result}
        )
    return None

@router.get("/", response_model=list[AccessCardResponse])
def list_access_cards(
    limit: int = Query(10, ge=0),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session)
) -> list[AccessCardResponse]:
    """
    Endpoint to list all access cards.

    Args:
        limit (int): Maximum number of access cards to return.
        offset (int): Number of cards to skip before starting to collect the result set.
        db (Session): Database session dependency.

    Returns:
        list[AccessCards]: List of all access cards.
    """
    return AccessCardService.list_access_cards(
        db=db, limit=limit, offset=offset)

@router.patch("/{access_card_id}/state", response_model=AccessCardResponse,
              status_code=status.HTTP_200_OK,
              responses={
                status.HTTP_404_NOT_FOUND:{
                     "description": "User or Card not found"
                 },
                 status.HTTP_400_BAD_REQUEST:{
                     "description": "Invalid user or card state"
                 }
              })
def update_card_state(
    access_card_id: int,
    payload: AccessCardStatusUpdate,
    db: Session = Depends(get_db_session)
) -> AccessCardResponse:
    """
    Endpoint to update 'is_active' state of the acccess card
    
    Args:
        access_card_id (int): ID of the access card
        payload (AccessCardUpdateState): The state update request payload.
        db (Session): Database session dependency.

    Returns:
        UserResponse: The updated access card response.
    """
    
    access_card = AccessCardService.update_access_card_state(
        db=db,
        access_card_id=access_card_id,
        state_data=payload.is_active,
    )
    
    if isinstance(access_card, str):
        status_code = ACCESS_CARD_TO_HTTPS_STATUS.get(access_card)
        raise HTTPException(
            status_code=status_code,
            detail={"reason": access_card}
        )
    return access_card