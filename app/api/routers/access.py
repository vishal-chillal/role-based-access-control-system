"""
API router for access control endpoints.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.services.access_control_service import AccessControlService
from app.schemas.access import AccessCheckRequest, AccessCheckResponse

router = APIRouter(
    prefix="/access",
    tags=["access"],
)

@router.post("/check", response_model=AccessCheckResponse)
def check_access(
    payload: AccessCheckRequest,
    db: Session = Depends(get_db_session)
) -> AccessCheckResponse:
    """
    Endpoint to check access for a given card UID and door ID.

    Args:
        payload (AccessCheckRequest): The access check request payload.
        db (Session): Database session dependency.

    Returns:
        AccessCheckResponse: The access check response.
    """
    access_granted, reason = AccessControlService.check_access(
        db=db,
        card_uid=payload.card_uid,
        door_id=payload.door_id
    )
    return AccessCheckResponse(
        access_granted=access_granted,
        reason=reason
    )