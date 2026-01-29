"""
Maps access control service results to HTTP status codes.
"""

from fastapi import status

from app.core.constants import (
    AccessCardManagementReason,
    AccessDecisionReason,
    DoorManagementReason,
    RoleDoorMappingReason,
    RoleManagementReason,
    UserManagementReason,
)

ACCESS_REASON_TO_HTTP_STATUS = {
    AccessDecisionReason.ACCESS_GRANTED: status.HTTP_200_OK,
    AccessDecisionReason.INVALID_OR_INACTIVE_CARD: status.HTTP_401_UNAUTHORIZED,
    AccessDecisionReason.INACTIVE_USER: status.HTTP_403_FORBIDDEN,
    AccessDecisionReason.ROLE_HAS_NO_ACCESS: status.HTTP_403_FORBIDDEN,
}

ROLE_REASON_TO_HTTP_STATUS = {
    RoleManagementReason.ROLE_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    RoleManagementReason.ROLE_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    RoleManagementReason.ROLE_IS_BEING_USED: status.HTTP_400_BAD_REQUEST,
}

DOOR_REASON_TO_HTTP_STATUS = {
    DoorManagementReason.DOOR_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    DoorManagementReason.DOOR_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}

ROLE_DOOR_MAPPING_REASON_TO_HTTP_STATUS = {
    RoleDoorMappingReason.MAPPING_GRANTED: status.HTTP_201_CREATED,
    RoleManagementReason.ROLE_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    DoorManagementReason.DOOR_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    RoleDoorMappingReason.MAPPING_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    RoleDoorMappingReason.MAPPING_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}

USER_REASON_TO_HTTP_STATUS = {
    UserManagementReason.USER_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    RoleManagementReason.ROLE_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    UserManagementReason.INVALID_STATUS: status.HTTP_400_BAD_REQUEST,
    UserManagementReason.USER_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}

ACCESS_CARD_TO_HTTPS_STATUS = {
    AccessCardManagementReason.CARD_ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    UserManagementReason.USER_NOT_FOUND: status.HTTP_404_NOT_FOUND,
    UserManagementReason.INVALID_STATUS: status.HTTP_400_BAD_REQUEST,
    AccessCardManagementReason.CARD_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}
