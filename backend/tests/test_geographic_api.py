"""
API tests for PropIntel geographic analysis endpoints.
"""

from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.main import app
from app.db.dependencies import get_db
from app.api.routes import geographic


client = TestClient(app)


def override_get_db():
    """Provide a mock database session for API tests."""
    yield MagicMock()


app.dependency_overrides[get_db] = override_get_db


def test_district_price_analysis_returns_success(monkeypatch):
    """Verify that district price analysis returns HTTP 200."""

    expected_data = [
        {
            "district": "Kathmandu",
            "property_count": 150,
            "median_price_per_aana": 2_000_000.0,
            "average_price_per_aana": 2_200_000.0,
        }
    ]

    monkeypatch.setattr(
        geographic,
        "get_district_price_analysis",
        lambda db: expected_data,
    )

    response = client.get(
        "/api/v1/geographic/district-prices/"
    )

    assert response.status_code == 200
    assert response.json() == expected_data


def test_district_price_analysis_returns_expected_fields(monkeypatch):
    """Verify that district analysis contains the expected fields."""

    monkeypatch.setattr(
        geographic,
        "get_district_price_analysis",
        lambda db: [
            {
                "district": "Lalitpur",
                "property_count": 100,
                "median_price_per_aana": 1_800_000.0,
                "average_price_per_aana": 1_900_000.0,
            }
        ],
    )

    response = client.get(
        "/api/v1/geographic/district-prices/"
    )

    result = response.json()[0]

    assert "district" in result
    assert "property_count" in result
    assert "median_price_per_aana" in result
    assert "average_price_per_aana" in result


def test_properties_for_map_returns_success(monkeypatch):
    """Verify that the map properties endpoint returns HTTP 200."""

    expected_data = [
        {
            "id": 2077,
            "title": "Land for sale in Harisiddhi",
            "type": "Land",
            "district": "Lalitpur",
            "locality": "Harisiddhi",
            "price_npr": 11025000,
            "area_aana": 5.25,
            "lat": 27.65,
            "lon": 85.32,
        }
    ]

    monkeypatch.setattr(
        geographic,
        "get_properties_for_map",
        lambda db, limit: expected_data,
    )

    response = client.get(
        "/api/v1/geographic/properties/"
    )

    assert response.status_code == 200
    assert response.json() == expected_data


def test_properties_for_map_passes_limit(monkeypatch):
    """Verify that the requested limit is passed to the service."""

    received_limits = []

    def mock_get_properties(db, limit):
        received_limits.append(limit)
        return []

    monkeypatch.setattr(
        geographic,
        "get_properties_for_map",
        mock_get_properties,
    )

    response = client.get(
        "/api/v1/geographic/properties/?limit=500"
    )

    assert response.status_code == 200
    assert received_limits == [500]


def test_properties_for_map_rejects_invalid_limit():
    """Verify that an invalid map property limit returns HTTP 422."""

    response = client.get(
        "/api/v1/geographic/properties/?limit=0"
    )

    assert response.status_code == 422


def test_properties_for_map_rejects_limit_above_maximum():
    """Verify that a limit above 5000 returns HTTP 422."""

    response = client.get(
        "/api/v1/geographic/properties/?limit=5001"
    )

    assert response.status_code == 422