"""
Maps access control service results to HTTP status codes.
"""

from fastapi import status
from app.core.constants import (
    AccessDecisionReason,
    RoleManagementReason,
    DoorManagementReason)

ACCESS_REASON_TO_HTTP_STATUS = {
    AccessDecisionReason.ACCESS_GRANTED: status.HTTP_200_OK,
    AccessDecisionReason.INVALID_OR_INACTIVE_CARD: status.HTTP_401_UNAUTHORIZED,
    AccessDecisionReason.INACTIVE_USER: status.HTTP_403_FORBIDDEN,
    AccessDecisionReason.ROLE_HAS_NO_ACCESS: status.HTTP_403_FORBIDDEN,
}

ROLE_REASON_TO_HTTP_STATUS = {
    RoleManagementReason.ROLE_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    RoleManagementReason.ROLE_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}

DOOR_REASON_TO_HTTP_STATUS = {
    DoorManagementReason.DOOR_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    DoorManagementReason.DOOR_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}