"""
Main application entry point for the Office Access Control API.

This module initializes the FastAPI application and registers
core routes and middleware.
"""

from fastapi import FastAPI
from app.api.routers.users import router as users_router
from app.api.routers.access import router as access_router
from app.api.routers.roles import router as roles_router
from app.api.routers.doors import router as doors_router
from app.api.routers.role_doors import router as role_doors_router
from app.api.routers.access_cards import router as access_card_router

app = FastAPI(
    title="Office Access Control API",
    version="v1",
    description="Role-Based Access Control system for office doors"
)

app.include_router(access_router)
app.include_router(roles_router)
app.include_router(doors_router)
app.include_router(users_router)
app.include_router(role_doors_router)
app.include_router(access_card_router)

@app.get("/health", tags=["health"])
def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Service health status.
    """
    return {"status": "ok"}
