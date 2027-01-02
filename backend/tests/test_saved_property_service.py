"""
Tests for the saved-property service.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import IntegrityError

from app.services.saved_property_service import (
    DUPLICATE_SAVED_PROPERTY_CONSTRAINT,
    get_saved_properties,
    get_saved_property,
    is_duplicate_saved_property_error,
    remove_saved_property,
    save_property,
)


def test_save_property_creates_saved_record():
    """Verify that an existing property can be saved."""

    db = MagicMock()

    property_record = SimpleNamespace(id=1)
    saved_record = SimpleNamespace(
        id=1,
        user_id=10,
        property_id=1,
    )

    db.get.return_value = property_record
    db.scalar.return_value = None
    db.refresh.side_effect = lambda record: None

    def add_saved_record(record):
        record.id = saved_record.id

    db.add.side_effect = add_saved_record

    result = save_property(
        db=db,
        user_id=10,
        property_id=1,
    )

    assert result.user_id == 10
    assert result.property_id == 1
    db.add.assert_called_once()
    db.commit.assert_called_once()


def test_save_property_returns_existing_record():
    """Verify that duplicate saved properties are not created."""

    db = MagicMock()

    existing_record = SimpleNamespace(
        id=1,
        user_id=10,
        property_id=1,
    )

    db.get.return_value = SimpleNamespace(id=1)
    db.scalar.return_value = existing_record

    result = save_property(
        db=db,
        user_id=10,
        property_id=1,
    )

    assert result == existing_record
    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_save_property_returns_none_for_nonexistent_property():
    """Verify that a nonexistent property cannot be saved."""

    db = MagicMock()
    db.get.return_value = None

    result = save_property(
        db=db,
        user_id=10,
        property_id=999,
    )

    assert result is None
    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_get_saved_properties_returns_user_records():
    """Verify that saved properties are retrieved for a user."""

    db = MagicMock()

    expected_records = [
        SimpleNamespace(id=1, user_id=10, property_id=101),
        SimpleNamespace(id=2, user_id=10, property_id=102),
    ]

    db.scalars.return_value.all.return_value = expected_records

    result = get_saved_properties(
        db=db,
        user_id=10,
    )

    assert result == expected_records
    assert len(result) == 2
    db.scalars.assert_called_once()


def test_get_saved_properties_returns_empty_list():
    """Verify that an empty list is returned when no properties are saved."""

    db = MagicMock()
    db.scalars.return_value.all.return_value = []

    result = get_saved_properties(
        db=db,
        user_id=10,
    )

    assert result == []


def test_remove_saved_property_deletes_record():
    """Verify that a saved property can be removed."""

    db = MagicMock()

    saved_record = SimpleNamespace(
        id=1,
        user_id=10,
        property_id=101,
    )

    db.scalar.return_value = saved_record

    result = remove_saved_property(
        db=db,
        user_id=10,
        property_id=101,
    )

    assert result is True
    db.delete.assert_called_once_with(saved_record)
    db.commit.assert_called_once()


def test_remove_saved_property_returns_false_if_not_found():
    """Verify that removing a nonexistent saved property returns False."""

    db = MagicMock()
    db.scalar.return_value = None

    result = remove_saved_property(
        db=db,
        user_id=10,
        property_id=999,
    )

    assert result is False
    db.delete.assert_not_called()
    db.commit.assert_not_called()


def test_get_saved_property_returns_matching_record():
    """Verify that a saved property can be fetched by user and property ID."""

    db = MagicMock()
    expected_record = SimpleNamespace(id=1, user_id=10, property_id=101)
    db.scalar.return_value = expected_record

    result = get_saved_property(db=db, user_id=10, property_id=101)

    assert result == expected_record
    db.scalar.assert_called_once()


def test_save_property_rolls_back_on_integrity_error():
    """Verify that IntegrityError triggers a rollback and is re-raised."""

    db = MagicMock()
    db.get.return_value = SimpleNamespace(id=1)
    db.scalar.return_value = None
    db.commit.side_effect = IntegrityError("INSERT", {}, Exception("dup"))

    with pytest.raises(IntegrityError):
        save_property(db=db, user_id=10, property_id=1)

    db.rollback.assert_called_once()
    db.refresh.assert_not_called()


@pytest.mark.parametrize(
    ("sqlstate", "constraint_name", "expected"),
    [
        ("23505", DUPLICATE_SAVED_PROPERTY_CONSTRAINT, True),
        ("23503", "saved_properties_property_id_fkey", False),
        ("23503", "saved_properties_user_id_fkey", False),
        ("23505", "saved_properties_pkey", False),
        ("23505", None, False),
        (None, DUPLICATE_SAVED_PROPERTY_CONSTRAINT, False),
    ],
)
def test_is_duplicate_saved_property_error(
    sqlstate, constraint_name, expected
):
    """Verify exact constraint matching for duplicate saved-property errors."""

    orig = SimpleNamespace(
        sqlstate=sqlstate,
        diag=SimpleNamespace(constraint_name=constraint_name),
    )
    exc = IntegrityError("INSERT", {}, orig)

    assert is_duplicate_saved_property_error(exc) is expected


def test_is_duplicate_saved_property_error_handles_missing_orig():
    """Verify False is returned when IntegrityError has no original error."""

    exc = IntegrityError("INSERT", {}, None)

    assert is_duplicate_saved_property_error(exc) is False
