"""
API router for access control endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.api.http_status_mapper import ACCESS_REASON_TO_HTTP_STATUS
from app.schemas.access import AccessCheckRequest, AccessCheckResponse
from app.services.access_control_service import AccessControlService

router = APIRouter(
    prefix="/access",
    tags=["Access Control"],
)


@router.post(
    "/check",
    response_model=AccessCheckResponse,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Invalid or inactive card"
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Inactive user or role has no access"
        },
    },
)
def check_access(
    payload: AccessCheckRequest, db: Session = Depends(get_db_session)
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
        db=db, card_uid=payload.card_uid, door_id=payload.door_id
    )
    status_code = ACCESS_REASON_TO_HTTP_STATUS.get(reason)

    if not access_granted:
        raise HTTPException(
            status_code=status_code,
            detail={"access_granted": access_granted, "reason": reason},
        )

    return AccessCheckResponse(access_granted=access_granted, reason=reason)
