"""
Tests for the PropIntel comparison service.
"""

from unittest.mock import MagicMock

from sqlalchemy.orm import Session

from app.services.comparison_service import compare_properties


def test_compare_properties_returns_matching_records():
    """Verify that matching properties are returned."""

    db = MagicMock(spec=Session)

    db.scalars.return_value.all.return_value = [
        MagicMock(id=2077),
        MagicMock(id=2078),
    ]

    result = compare_properties(db, [2077, 2078])

    assert len(result) == 2
    assert result[0].id == 2077
    assert result[1].id == 2078


def test_compare_properties_returns_empty_for_missing_ids():
    """Verify that an empty result is returned when no properties match."""

    db = MagicMock(spec=Session)
    db.scalars.return_value.all.return_value = []

    result = compare_properties(db, [99999, 99998])

    assert result == []


def test_compare_properties_uses_selected_property_ids():
    """Verify that the query filters using the supplied property IDs."""

    db = MagicMock(spec=Session)
    db.scalars.return_value.all.return_value = []

    compare_properties(db, [2077, 2078, 2079])

    statement = db.scalars.call_args.args[0]

    compiled = statement.compile()

    assert "properties.id IN" in str(compiled)
    assert set(compiled.params.values()) == {2077, 2078, 2079}