"""
Main application entry point for the Office Access Control API.

This module initializes the FastAPI application and registers
core routes and middleware.
"""

from fastapi import FastAPI

app = FastAPI(
    title="Office Access Control API",
    version="v1",
    description="Role-Based Access Control system for office doors"
)

@app.get("/health", tags=["health"])
def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Service health status.
    """
    return {"status": "ok"}
