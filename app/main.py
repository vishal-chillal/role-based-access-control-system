"""
Main application entry point for the Office Access Control API.

This module initializes the FastAPI application, registers core routes,
middleware, and provides health check functionality.
"""

from fastapi import FastAPI

from app.api.routers.access import router as access_router
from app.api.routers.access_cards import router as access_card_router
from app.api.routers.doors import router as doors_router
from app.api.routers.role_doors import router as role_doors_router
from app.api.routers.roles import router as roles_router
from app.api.routers.users import router as users_router
from app.middleware.logging_middleware import (
    LoggingMiddleware as logging_middleware,
)

app = FastAPI(
    title="Office Access Control API",
    version="v1",
    description=(
        "Role-Based Access Control (RBAC) system for managing physical "
        "office access through access cards and door readers."
    ),
    contact={
        "name": "Support",
        "url": "https://github.com/vishal-k3gster/fast_rbac",
    },
)
# add middleware layer
app.add_middleware(logging_middleware)

# Include API routers
app.include_router(access_router, prefix="/api/v1")
app.include_router(roles_router, prefix="/api/v1")
app.include_router(doors_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(role_doors_router, prefix="/api/v1")
app.include_router(access_card_router, prefix="/api/v1")


@app.get("/health", tags=["Health Check"])
def health_check() -> dict[str, str]:
    """
    Health check endpoint for monitoring service availability.

    Returns:
        dict: Service health status with timestamp.
    """
    return {"status": "ok"}
