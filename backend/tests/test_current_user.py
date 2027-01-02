"""
Tests for the current-user authentication dependency.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.db import dependencies


def test_get_current_user_returns_authenticated_user(monkeypatch):
    """Verify that a valid token returns the corresponding user."""

    expected_user = SimpleNamespace(
        id=1,
        email="test@example.com",
        is_active=True,
    )

    db = MagicMock()
    db.get.return_value = expected_user

    monkeypatch.setattr(
        dependencies,
        "decode_access_token",
        lambda token: {"sub": "1"},
    )

    user = dependencies.get_current_user(
        token="valid-test-token",
        db=db,
    )

    assert user == expected_user
    db.get.assert_called_once_with(dependencies.User, 1)


def test_get_current_user_rejects_invalid_token(monkeypatch):
    """Verify that an invalid token returns HTTP 401."""

    db = MagicMock()

    monkeypatch.setattr(
        dependencies,
        "decode_access_token",
        lambda token: None,
    )

    with pytest.raises(HTTPException) as exc_info:
        dependencies.get_current_user(
            token="invalid-token",
            db=db,
        )

    assert exc_info.value.status_code == 401
    db.get.assert_not_called()


def test_get_current_user_rejects_missing_subject(monkeypatch):
    """Verify that a token without a subject returns HTTP 401."""

    db = MagicMock()

    monkeypatch.setattr(
        dependencies,
        "decode_access_token",
        lambda token: {"some_claim": "value"},
    )

    with pytest.raises(HTTPException) as exc_info:
        dependencies.get_current_user(
            token="token-without-subject",
            db=db,
        )

    assert exc_info.value.status_code == 401
    db.get.assert_not_called()


def test_get_current_user_rejects_nonexistent_user(monkeypatch):
    """Verify that a token for a nonexistent user returns HTTP 401."""

    db = MagicMock()
    db.get.return_value = None

    monkeypatch.setattr(
        dependencies,
        "decode_access_token",
        lambda token: {"sub": "999"},
    )

    with pytest.raises(HTTPException) as exc_info:
        dependencies.get_current_user(
            token="valid-token",
            db=db,
        )

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_inactive_user(monkeypatch):
    """Verify that an inactive user cannot access protected resources."""

    inactive_user = SimpleNamespace(
        id=1,
        email="inactive@example.com",
        is_active=False,
    )

    db = MagicMock()
    db.get.return_value = inactive_user

    monkeypatch.setattr(
        dependencies,
        "decode_access_token",
        lambda token: {"sub": "1"},
    )

    with pytest.raises(HTTPException) as exc_info:
        dependencies.get_current_user(
            token="valid-token",
            db=db,
        )

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_invalid_user_id(monkeypatch):
    """Verify that a non-numeric user ID returns HTTP 401."""

    db = MagicMock()

    monkeypatch.setattr(
        dependencies,
        "decode_access_token",
        lambda token: {"sub": "invalid-id"},
    )

    with pytest.raises(HTTPException) as exc_info:
        dependencies.get_current_user(
            token="invalid-user-id-token",
            db=db,
        )

    assert exc_info.value.status_code == 401
    db.get.assert_not_called()
