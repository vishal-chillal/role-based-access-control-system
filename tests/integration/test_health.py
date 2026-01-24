"""
Integration tests for the health check endpoint.

Tests the /health endpoint which is used for monitoring application status
and readiness. This endpoint should always respond with 200 and status='ok'.

Test Coverage:
    - Health check returns 200 status code
    - Health check response contains correct status field
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    """
    Test the /health endpoint returns healthy status.

    Verifies that the health check endpoint is working and returns the
    expected response indicating the application is running and healthy.

    Expected:
        - Status code: 200 OK
        - Response body: {"status": "ok"}
    """
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
