"""
Tests for the PropIntel property service.
"""

from unittest.mock import MagicMock

from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Session

from app.services.property_service import get_all_properties


def test_filter_properties_by_minimum_price():
    """Verify that the minimum price filter is applied."""

    db = MagicMock(spec=Session)

    get_all_properties(db=db, min_price=5_000_000)

    statement = db.scalars.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "price_npr >=" in str(compiled)
    assert 5_000_000 in compiled.params.values()


def test_filter_properties_by_maximum_price():
    """Verify that the maximum price filter is applied."""

    db = MagicMock(spec=Session)

    get_all_properties(db=db, max_price=10_000_000)

    statement = db.scalars.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "price_npr <=" in str(compiled)
    assert 10_000_000 in compiled.params.values()


def test_filter_properties_by_price_range():
    """Verify that both price filters are applied together."""

    db = MagicMock(spec=Session)

    get_all_properties(
        db=db,
        min_price=5_000_000,
        max_price=10_000_000,
    )

    statement = db.scalars.call_args.args[0]
    compiled = statement.compile(dialect=postgresql.dialect())

    assert "price_npr >=" in str(compiled)
    assert "price_npr <=" in str(compiled)
    assert 5_000_000 in compiled.params.values()
    assert 10_000_000 in compiled.params.values()
