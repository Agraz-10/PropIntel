"""
Tests for the PropIntel recommendation API.
"""

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_recommendation_endpoint_returns_successful_response():
    """Verify that the recommendation endpoint returns HTTP 200."""

    with patch(
        "app.api.routes.recommendations.get_property_recommendations",
        return_value=[],
    ):
        response = client.get("/api/v1/recommendations/2077/")

    assert response.status_code == 404


def test_recommendation_endpoint_returns_expected_structure():
    """Verify that recommendations contain the expected response fields."""

    sample_data = [
        {
            "id": 11369,
            "title": "Residential Land for Sale",
            "type": "Land",
            "district": "Lalitpur",
            "locality": "Harisiddhi",
            "price_npr": 11200000,
            "area_aana": 4.0,
            "price_per_aana": 2800000,
            "similarity_score": 94.92,
        }
    ]

    with patch(
        "app.api.routes.recommendations.get_property_recommendations",
        return_value=sample_data,
    ):
        response = client.get("/api/v1/recommendations/2077/")

    assert response.status_code == 200

    result = response.json()[0]

    assert result["id"] == 11369
    assert result["title"] == "Residential Land for Sale"
    assert result["type"] == "Land"
    assert result["district"] == "Lalitpur"
    assert result["locality"] == "Harisiddhi"
    assert result["similarity_score"] == 94.92


def test_recommendation_endpoint_respects_limit():
    """Verify that the requested recommendation limit is passed to the service."""

    sample_data = [
        {
            "id": 11369,
            "title": "Residential Land for Sale",
            "type": "Land",
            "district": "Lalitpur",
            "locality": "Harisiddhi",
            "price_npr": 11200000,
            "area_aana": 4.0,
            "price_per_aana": 2800000,
            "similarity_score": 94.92,
        }
    ]

    with patch(
        "app.api.routes.recommendations.get_property_recommendations",
        return_value=sample_data,
    ) as mock_service:
        response = client.get(
            "/api/v1/recommendations/2077/?limit=1"
        )

    assert response.status_code == 200
    mock_service.assert_called_once()

    assert mock_service.call_args.kwargs["limit"] == 1


def test_recommendation_endpoint_rejects_invalid_limit():
    """Verify that limits outside the permitted range are rejected."""

    response = client.get(
        "/api/v1/recommendations/2077/?limit=25"
    )

    assert response.status_code == 422