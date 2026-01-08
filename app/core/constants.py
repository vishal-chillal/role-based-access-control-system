"""
Application-wide constants.
"""

class AccessDecisionReason:
    """Reasons for access control decisions."""

    ACCESS_GRANTED = "ACCESS_GRANTED"
    INVALID_OR_INACTIVE_CARD = "INVALID_OR_INACTIVE_CARD"
    INACTIVE_USER = "INACTIVE_USER"
    ROLE_HAS_NO_ACCESS = "ROLE_HAS_NO_ACCESS"