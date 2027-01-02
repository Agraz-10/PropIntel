"""
Tests for the PropIntel comparison API.
"""

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_comparison_endpoint_returns_successful_response():
    """Verify that the comparison endpoint returns HTTP 200."""

    sample_data = [
        {
            "id": 2077,
            "title": "Land for sale at Harisiddhi, Lalitpur",
            "type": "Land",
            "district": "Lalitpur",
            "locality": "Harisiddhi",
            "price_npr": 11025000,
            "area_aana": 5.25,
            "price_per_aana": 2100000,
            "rooms": None,
            "bathrooms": None,
            "floors": None,
            "listed": None,
        },
        {
            "id": 2078,
            "title": "Land for sale at Bharatpur, Chitwan",
            "type": "Land",
            "district": "Chitwan",
            "locality": "Bharatpur",
            "price_npr": 78000000,
            "area_aana": 69.226,
            "price_per_aana": 1126778,
            "rooms": None,
            "bathrooms": None,
            "floors": None,
            "listed": None,
        },
    ]

    with patch(
        "app.api.routes.comparison.compare_properties",
        return_value=sample_data,
    ):
        response = client.get(
            "/api/v1/properties/compare/?ids=2077&ids=2078"
        )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_comparison_endpoint_returns_expected_fields():
    """Verify that the comparison response contains expected fields."""

    sample_data = [
        {
            "id": 2077,
            "title": "Land for sale at Harisiddhi, Lalitpur",
            "type": "Land",
            "district": "Lalitpur",
            "locality": "Harisiddhi",
            "price_npr": 11025000,
            "area_aana": 5.25,
            "price_per_aana": 2100000,
            "rooms": None,
            "bathrooms": None,
            "floors": None,
            "listed": None,
        },
        {
            "id": 2078,
            "title": "Land for sale at Bharatpur, Chitwan",
            "type": "Land",
            "district": "Chitwan",
            "locality": "Bharatpur",
            "price_npr": 78000000,
            "area_aana": 69.226,
            "price_per_aana": 1126778,
            "rooms": None,
            "bathrooms": None,
            "floors": None,
            "listed": None,
        },
    ]

    with patch(
        "app.api.routes.comparison.compare_properties",
        return_value=sample_data,
    ):
        response = client.get(
            "/api/v1/properties/compare/?ids=2077&ids=2078"
        )

    result = response.json()[0]

    assert result["id"] == 2077
    assert result["title"] == "Land for sale at Harisiddhi, Lalitpur"
    assert result["type"] == "Land"
    assert result["district"] == "Lalitpur"
    assert result["locality"] == "Harisiddhi"
    assert result["price_npr"] == 11025000
    assert result["area_aana"] == 5.25


def test_comparison_endpoint_rejects_duplicate_ids():
    """Verify that duplicate property IDs are rejected."""

    response = client.get(
        "/api/v1/properties/compare/?ids=2077&ids=2077"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Duplicate property IDs are not allowed."


def test_comparison_endpoint_rejects_missing_properties():
    """Verify that missing properties return HTTP 404."""

    with patch(
        "app.api.routes.comparison.compare_properties",
        return_value=[],
    ):
        response = client.get(
            "/api/v1/properties/compare/?ids=2077&ids=99999"
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "One or more properties were not found."


def test_comparison_endpoint_rejects_too_few_ids():
    """Verify that fewer than two property IDs are rejected."""

    response = client.get(
        "/api/v1/properties/compare/?ids=2077"
    )

    assert response.status_code == 422


def test_comparison_endpoint_rejects_too_many_ids():
    """Verify that more than five property IDs are rejected."""

    response = client.get(
        "/api/v1/properties/compare/?ids=2077&ids=2078&ids=2079&ids=2080&ids=2081&ids=2082"
    )

    assert response.status_code == 422