"""
Tests for the saved-property API routes.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.api.routes import saved_properties


def test_get_saved_properties_returns_saved_properties():
    """Verify that saved properties are returned for an existing user."""

    user = SimpleNamespace(id=1)

    saved_property = SimpleNamespace(
        id=1,
        user_id=1,
        property_id=2077,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user
    db.query.return_value.filter.return_value.all.return_value = [
        saved_property
    ]

    result = saved_properties.get_saved_properties(
        user_id=1,
        db=db,
    )

    assert result == [saved_property]


def test_get_saved_properties_rejects_nonexistent_user():
    """Verify that a nonexistent user returns HTTP 404."""

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        saved_properties.get_saved_properties(
            user_id=999,
            db=db,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "User not found"


def test_save_property_creates_saved_property():
    """Verify that a property can be saved successfully."""

    user = SimpleNamespace(id=1)
    property_item = SimpleNamespace(id=2077)

    db = MagicMock()

    db.query.return_value.filter.return_value.first.side_effect = [
        user,
        property_item,
        None,
    ]

    result = saved_properties.save_property(
        user_id=1,
        property_id=2077,
        db=db,
    )

    assert result["message"] == "Property saved successfully"
    assert result["saved_property"].user_id == 1
    assert result["saved_property"].property_id == 2077

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()


def test_save_property_rejects_nonexistent_user():
    """Verify that saving a property for a nonexistent user returns HTTP 404."""

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        saved_properties.save_property(
            user_id=999,
            property_id=2077,
            db=db,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "User not found"
    db.add.assert_not_called()


def test_save_property_rejects_nonexistent_property():
    """Verify that a nonexistent property returns HTTP 404."""

    user = SimpleNamespace(id=1)

    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        user,
        None,
    ]

    with pytest.raises(HTTPException) as exc_info:
        saved_properties.save_property(
            user_id=1,
            property_id=9999,
            db=db,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Property not found"
    db.add.assert_not_called()


def test_save_property_rejects_duplicate_saved_property():
    """Verify that an already saved property returns HTTP 409."""

    user = SimpleNamespace(id=1)
    property_item = SimpleNamespace(id=2077)
    existing_saved_property = SimpleNamespace(
        user_id=1,
        property_id=2077,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        user,
        property_item,
        existing_saved_property,
    ]

    with pytest.raises(HTTPException) as exc_info:
        saved_properties.save_property(
            user_id=1,
            property_id=2077,
            db=db,
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Property is already saved"
    db.add.assert_not_called()


def test_remove_saved_property_deletes_saved_property():
    """Verify that a saved property can be removed successfully."""

    saved_property = SimpleNamespace(
        id=1,
        user_id=1,
        property_id=2077,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = (
        saved_property
    )

    result = saved_properties.remove_saved_property(
        user_id=1,
        property_id=2077,
        db=db,
    )

    assert result["message"] == (
        "Property removed from saved properties successfully"
    )

    db.delete.assert_called_once_with(saved_property)
    db.commit.assert_called_once()


def test_remove_saved_property_rejects_nonexistent_record():
    """Verify that a missing saved property returns HTTP 404."""

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        saved_properties.remove_saved_property(
            user_id=1,
            property_id=2077,
            db=db,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Saved property not found"

    db.delete.assert_not_called()
