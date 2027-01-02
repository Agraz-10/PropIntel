"""
Tests for the PropIntel recommendation service.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

from sqlalchemy.orm import Session

from app.services.recommendation_service import get_property_recommendations


def test_recommendations_return_empty_for_missing_property():
    """Verify that no recommendations are returned for an invalid property ID."""

    db = MagicMock(spec=Session)
    db.get.return_value = None

    result = get_property_recommendations(db, property_id=999)

    assert result == []


def test_recommendations_exclude_selected_property():
    """Verify that the selected property is not recommended."""

    db = MagicMock(spec=Session)

    selected_property = SimpleNamespace(
        id=1,
        type="Land",
        district="Kathmandu",
        locality="Baneshwor",
        price_npr=10_000_000,
        area_aana=4,
    )

    db.get.return_value = selected_property
    db.scalars.return_value.all.return_value = []

    result = get_property_recommendations(db, property_id=1)

    assert result == []


def test_recommendations_calculate_similarity_score():
    """Verify that matching properties receive the expected similarity score."""

    db = MagicMock(spec=Session)

    selected_property = SimpleNamespace(
        id=1,
        type="Land",
        district="Kathmandu",
        locality="Baneshwor",
        price_npr=10_000_000,
        area_aana=4,
    )

    recommended_property = SimpleNamespace(
        id=2,
        title="Land for sale in Baneshwor",
        type="Land",
        district="Kathmandu",
        locality="Baneshwor",
        price_npr=10_000_000,
        area_aana=4,
        price_per_aana=2_500_000,
    )

    db.get.return_value = selected_property
    db.scalars.return_value.all.return_value = [recommended_property]

    result = get_property_recommendations(db, property_id=1)

    assert len(result) == 1
    assert result[0]["id"] == 2
    assert result[0]["similarity_score"] == 100.0


def test_recommendations_are_sorted_by_similarity():
    """Verify that the highest-scoring property appears first."""

    db = MagicMock(spec=Session)

    selected_property = SimpleNamespace(
        id=1,
        type="Land",
        district="Kathmandu",
        locality="Baneshwor",
        price_npr=10_000_000,
        area_aana=4,
    )

    matching_property = SimpleNamespace(
        id=2,
        title="Matching land",
        type="Land",
        district="Kathmandu",
        locality="Baneshwor",
        price_npr=10_000_000,
        area_aana=4,
        price_per_aana=2_500_000,
    )

    less_matching_property = SimpleNamespace(
        id=3,
        title="Other land",
        type="Land",
        district="Lalitpur",
        locality="Patan",
        price_npr=10_000_000,
        area_aana=4,
        price_per_aana=2_500_000,
    )

    db.get.return_value = selected_property
    db.scalars.return_value.all.return_value = [
        less_matching_property,
        matching_property,
    ]

    result = get_property_recommendations(db, property_id=1)

    assert result[0]["id"] == 2
    assert result[1]["id"] == 3


def test_recommendations_respect_limit():
    """Verify that the number of recommendations respects the limit."""

    db = MagicMock(spec=Session)

    selected_property = SimpleNamespace(
        id=1,
        type="Land",
        district="Kathmandu",
        locality="Baneshwor",
        price_npr=10_000_000,
        area_aana=4,
    )

    properties = [
        SimpleNamespace(
            id=property_id,
            title=f"Land {property_id}",
            type="Land",
            district="Kathmandu",
            locality="Baneshwor",
            price_npr=10_000_000,
            area_aana=4,
            price_per_aana=2_500_000,
        )
        for property_id in range(2, 6)
    ]

    db.get.return_value = selected_property
    db.scalars.return_value.all.return_value = properties

    result = get_property_recommendations(
        db,
        property_id=1,
        limit=2,
    )

    assert len(result) == 2