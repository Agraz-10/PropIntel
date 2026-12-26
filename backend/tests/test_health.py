"""
Tests for the PropIntel health-check endpoint.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    """Verify that the health endpoint returns the expected response."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "success",
        "message": "PropIntel API is running.",
    }
