"""
Tests for the PropIntel price analysis service.
"""

from unittest.mock import MagicMock

from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Session

from app.services.price_analysis_service import get_price_baseline


def test_price_baseline_uses_median_calculation():
    """Verify that the service uses the median calculation."""

    db = MagicMock(spec=Session)
    db.execute.return_value.all.return_value = []

    get_price_baseline(db)

    statement = db.execute.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "percentile_cont" in str(compiled)
    assert 0.5 in compiled.params.values()


def test_price_baseline_excludes_invalid_prices():
    """Verify that missing and non-positive prices are excluded."""

    db = MagicMock(spec=Session)
    db.execute.return_value.all.return_value = []

    get_price_baseline(db)

    statement = db.execute.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "price_per_aana IS NOT NULL" in str(compiled)
    assert "price_per_aana >=" not in str(compiled)


def test_price_baseline_groups_by_district_and_type():
    """Verify that results are grouped by district and property type."""

    db = MagicMock(spec=Session)
    db.execute.return_value.all.return_value = []

    get_price_baseline(db)

    statement = db.execute.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "GROUP BY properties.district, properties.type" in str(compiled)


def test_price_baseline_returns_expected_fields():
    """Verify that the service returns the expected baseline fields."""

    db = MagicMock(spec=Session)

    db.execute.return_value.all.return_value = [
        MagicMock(
            district="Kathmandu",
            property_type="Land",
            median_price_per_aana=2_000_000,
            listing_count=150,
        )
    ]

    result = get_price_baseline(db)

    assert result == [
        {
            "district": "Kathmandu",
            "property_type": "Land",
            "median_price_per_aana": 2_000_000.0,
            "listing_count": 150,
        }
    ]
