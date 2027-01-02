"""
Tests for the PropIntel price analysis API.
"""

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_price_baseline_endpoint_returns_successful_response():
    """Verify that the price baseline endpoint returns HTTP 200."""

    with patch(
        "app.api.routes.price_analysis.get_price_baseline",
        return_value=[],
    ):
        response = client.get("/api/v1/price-analysis/baseline/")

    assert response.status_code == 200
    assert response.json() == []


def test_price_baseline_endpoint_returns_expected_structure():
    """Verify that the endpoint returns the expected response fields."""

    sample_data = [
        {
            "district": "Kathmandu",
            "property_type": "Land",
            "median_price_per_aana": 2_000_000.0,
            "listing_count": 150,
        }
    ]

    with patch(
        "app.api.routes.price_analysis.get_price_baseline",
        return_value=sample_data,
    ):
        response = client.get("/api/v1/price-analysis/baseline/")

    assert response.status_code == 200

    result = response.json()[0]

    assert result["district"] == "Kathmandu"
    assert result["property_type"] == "Land"
    assert result["median_price_per_aana"] == 2_000_000.0
    assert result["listing_count"] == 150


def test_price_baseline_endpoint_returns_multiple_records():
    """Verify that the endpoint can return multiple baseline records."""

    sample_data = [
        {
            "district": "Kathmandu",
            "property_type": "Land",
            "median_price_per_aana": 2_000_000.0,
            "listing_count": 150,
        },
        {
            "district": "Lalitpur",
            "property_type": "House",
            "median_price_per_aana": 3_500_000.0,
            "listing_count": 80,
        },
    ]

    with patch(
        "app.api.routes.price_analysis.get_price_baseline",
        return_value=sample_data,
    ):
        response = client.get("/api/v1/price-analysis/baseline/")

    assert response.status_code == 200
    assert len(response.json()) == 2
