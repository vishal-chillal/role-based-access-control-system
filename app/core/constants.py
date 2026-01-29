"""
Application-wide constants.
"""

from enum import Enum


class AccessDecisionReason:
    """Reasons for access control decisions."""

    ACCESS_GRANTED = "ACCESS_GRANTED"
    INVALID_OR_INACTIVE_CARD = "INVALID_OR_INACTIVE_CARD"
    INACTIVE_USER = "INACTIVE_USER"
    ROLE_HAS_NO_ACCESS = "ROLE_HAS_NO_ACCESS"


class RoleManagementReason:
    """Reasons for role management decisions."""

    ROLE_ALREADY_EXISTS = "ROLE_ALREADY_EXISTS"
    ROLE_NOT_FOUND = "ROLE_NOT_FOUND"
    ROLE_IS_BEING_USED = "ROLE IS BEING USED"


class DoorManagementReason:
    """Reasons for door management decisions."""

    DOOR_ALREADY_EXISTS = "DOOR_ALREADY_EXISTS"
    DOOR_NOT_FOUND = "DOOR_NOT_FOUND"


class RoleDoorMappingReason:
    """Reasons for role-door mapping decisions."""

    MAPPING_ALREADY_EXISTS = "MAPPING_ALREADY_EXISTS"
    MAPPING_NOT_FOUND = "MAPPING_NOT_FOUND"
    MAPPING_REVOKED = "MAPPING_REVOKED"
    MAPPING_GRANTED = "MAPPING_GRANTED"


class UserStatus(str, Enum):
    """User status enumeration."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    TERMINATED = "terminated"


class UserManagementReason:
    """Reasons for user management decisions."""

    USER_CREATED = "USER_CREATED"
    USER_ALREADY_EXISTS = "USER_ALREADY_EXISTS"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    INVALID_STATUS = "INVALID_STATUS"


class AccessCardManagementReason:
    CARD_CREATED = "CARD_CREATED"
    CARD_ALREADY_EXISTS = "CARD_ALREADY_EXISTS"
    CARD_NOT_FOUND = "CARD_NOT_FOUND"
