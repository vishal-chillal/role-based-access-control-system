"""
Maps access control service results to HTTP status codes.
"""

from fastapi import status
from app.core.constants import AccessDecisionReason

ACCESS_REASON_TO_HTTP_STATUS = {
    AccessDecisionReason.ACCESS_GRANTED: status.HTTP_200_OK,
    AccessDecisionReason.INVALID_OR_INACTIVE_CARD: status.HTTP_401_UNAUTHORIZED,
    AccessDecisionReason.INACTIVE_USER: status.HTTP_403_FORBIDDEN,
    AccessDecisionReason.ROLE_HAS_NO_ACCESS: status.HTTP_403_FORBIDDEN,
}