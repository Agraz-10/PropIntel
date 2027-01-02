"""
Tests for the PropIntel geographic analysis service.
"""

from unittest.mock import MagicMock

from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Session

from app.services.geographic_service import (
    get_district_price_analysis,
    get_properties_for_map,
)


def test_district_price_analysis_returns_expected_data():
    """Verify that district price statistics are returned correctly."""

    db = MagicMock(spec=Session)

    db.execute.return_value.all.return_value = [
        MagicMock(
            district="Kathmandu",
            property_count=150,
            median_price_per_aana=2_000_000,
            average_price_per_aana=2_200_000,
        )
    ]

    result = get_district_price_analysis(db)

    assert result == [
        {
            "district": "Kathmandu",
            "property_count": 150,
            "median_price_per_aana": 2_000_000.0,
            "average_price_per_aana": 2_200_000.0,
        }
    ]


def test_district_price_analysis_uses_median_and_average():
    """Verify that the query calculates median and average prices."""

    db = MagicMock(spec=Session)
    db.execute.return_value.all.return_value = []

    get_district_price_analysis(db)

    statement = db.execute.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "percentile_cont" in str(compiled)
    assert "avg(" in str(compiled)


def test_district_price_analysis_groups_by_district():
    """Verify that results are grouped by district."""

    db = MagicMock(spec=Session)
    db.execute.return_value.all.return_value = []

    get_district_price_analysis(db)

    statement = db.execute.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "GROUP BY properties.district" in str(compiled)


def test_properties_for_map_returns_records():
    """Verify that properties with coordinates are returned."""

    db = MagicMock(spec=Session)

    db.scalars.return_value.all.return_value = [
        MagicMock(id=2077, lat=27.65, lon=85.32),
        MagicMock(id=2078, lat=27.68, lon=85.34),
    ]

    result = get_properties_for_map(db)

    assert len(result) == 2
    assert result[0].id == 2077
    assert result[1].id == 2078


def test_properties_for_map_filters_valid_coordinates():
    """Verify that the query filters invalid or missing coordinates."""

    db = MagicMock(spec=Session)
    db.scalars.return_value.all.return_value = []

    get_properties_for_map(db)

    statement = db.scalars.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "properties.lat IS NOT NULL" in str(compiled)
    assert "properties.lon IS NOT NULL" in str(compiled)
    assert "BETWEEN" in str(compiled)


def test_properties_for_map_respects_limit():
    """Verify that the requested map record limit is applied."""

    db = MagicMock(spec=Session)
    db.scalars.return_value.all.return_value = []

    get_properties_for_map(db, limit=500)

    statement = db.scalars.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "LIMIT" in str(compiled)
    assert 500 in compiled.params.values()