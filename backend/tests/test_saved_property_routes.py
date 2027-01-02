"""
API tests for the saved-property routes using FastAPI TestClient.
"""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from app.api.routes import saved_properties
from app.db.dependencies import get_current_user, get_db
from app.main import app

client = TestClient(app)


class FakePgError(Exception):
    """Minimal exception exposing psycopg sqlstate and diag attributes."""

    def __init__(self, sqlstate: str | None, constraint_name: str | None):
        super().__init__(constraint_name or sqlstate or "integrity error")
        self.sqlstate = sqlstate
        self.diag = SimpleNamespace(constraint_name=constraint_name)


def make_integrity_error(
    sqlstate: str | None,
    constraint_name: str | None,
) -> IntegrityError:
    """Build an IntegrityError mimicking a psycopg PostgreSQL error."""

    return IntegrityError(
        "INSERT",
        {},
        FakePgError(sqlstate=sqlstate, constraint_name=constraint_name),
    )


@pytest.fixture
def mock_db():
    """Provide an isolated mock database session for each test."""
    return MagicMock()


@pytest.fixture
def authenticated_client(mock_db):
    """Provide a TestClient with mocked db and authenticated user overrides."""

    current_user = SimpleNamespace(id=1)

    previous_get_db = app.dependency_overrides.get(get_db)
    previous_get_current_user = app.dependency_overrides.get(get_current_user)

    def override_get_db():
        yield mock_db

    def override_get_current_user():
        return current_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    try:
        yield client, current_user, mock_db
    finally:
        if previous_get_db is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_get_db

        if previous_get_current_user is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = (
                previous_get_current_user
            )


@pytest.mark.parametrize(
    ("method", "url"),
    [
        ("GET", "/api/v1/saved-properties/"),
        ("POST", "/api/v1/saved-properties/2077/"),
        ("DELETE", "/api/v1/saved-properties/2077/"),
    ],
)
def test_saved_properties_reject_unauthenticated_access(method, url):
    """Verify that unauthenticated requests return HTTP 401."""

    previous_get_current_user = app.dependency_overrides.pop(
        get_current_user, None
    )

    try:
        response = client.request(method, url)
    finally:
        if previous_get_current_user is not None:
            app.dependency_overrides[get_current_user] = (
                previous_get_current_user
            )

    assert response.status_code == 401


def test_get_saved_properties_returns_saved_properties(
    authenticated_client, monkeypatch
):
    """Verify that saved properties are returned for the authenticated user."""

    test_client, current_user, db = authenticated_client
    created_at = datetime(2027, 1, 2, 8, 0, tzinfo=timezone.utc)

    saved_property = SimpleNamespace(
        id=1,
        user_id=current_user.id,
        property_id=2077,
        created_at=created_at,
    )

    mock_service = MagicMock(return_value=[saved_property])
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "get_saved_properties",
        mock_service,
    )

    response = test_client.get("/api/v1/saved-properties/")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "user_id": 1,
            "property_id": 2077,
            "created_at": created_at.isoformat().replace("+00:00", "Z"),
        }
    ]
    mock_service.assert_called_once_with(db=db, user_id=current_user.id)


def test_save_property_creates_saved_property(
    authenticated_client, monkeypatch
):
    """Verify that a property can be saved successfully."""

    test_client, current_user, db = authenticated_client
    created_at = datetime(2027, 1, 2, 8, 0, tzinfo=timezone.utc)

    saved_property = SimpleNamespace(
        id=1,
        user_id=current_user.id,
        property_id=2077,
        created_at=created_at,
    )

    mock_get = MagicMock(return_value=None)
    mock_save = MagicMock(return_value=saved_property)

    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "get_saved_property",
        mock_get,
    )
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "save_property",
        mock_save,
    )

    response = test_client.post("/api/v1/saved-properties/2077/")

    assert response.status_code == 201
    assert response.json() == {
        "message": "Property saved successfully",
        "saved_property": {
            "id": 1,
            "user_id": 1,
            "property_id": 2077,
            "created_at": created_at.isoformat().replace("+00:00", "Z"),
        },
    }
    mock_get.assert_called_once_with(
        db=db,
        user_id=current_user.id,
        property_id=2077,
    )
    mock_save.assert_called_once_with(
        db=db,
        user_id=current_user.id,
        property_id=2077,
    )


def test_save_property_rejects_nonexistent_property(
    authenticated_client, monkeypatch
):
    """Verify that saving a nonexistent property returns HTTP 404."""

    test_client, current_user, db = authenticated_client

    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "get_saved_property",
        MagicMock(return_value=None),
    )
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "save_property",
        MagicMock(return_value=None),
    )

    response = test_client.post("/api/v1/saved-properties/9999/")

    assert response.status_code == 404
    assert response.json()["detail"] == "Property not found"


def test_save_property_rejects_duplicate_saved_property(
    authenticated_client, monkeypatch
):
    """Verify that saving an already saved property returns HTTP 409."""

    test_client, current_user, db = authenticated_client

    existing_saved_property = SimpleNamespace(
        id=1,
        user_id=current_user.id,
        property_id=2077,
    )

    mock_save = MagicMock()
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "get_saved_property",
        MagicMock(return_value=existing_saved_property),
    )
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "save_property",
        mock_save,
    )

    response = test_client.post("/api/v1/saved-properties/2077/")

    assert response.status_code == 409
    assert response.json()["detail"] == "Property is already saved"
    mock_save.assert_not_called()


def test_save_property_handles_duplicate_constraint_integrity_error(
    authenticated_client, monkeypatch
):
    """Verify that uq_user_saved_property IntegrityError returns HTTP 409."""

    test_client, current_user, db = authenticated_client

    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "get_saved_property",
        MagicMock(return_value=None),
    )
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "save_property",
        MagicMock(
            side_effect=make_integrity_error(
                sqlstate="23505",
                constraint_name="uq_user_saved_property",
            )
        ),
    )

    response = test_client.post("/api/v1/saved-properties/2077/")

    assert response.status_code == 409
    assert response.json()["detail"] == "Property is already saved"
    db.rollback.assert_called_once()


@pytest.mark.parametrize(
    ("sqlstate", "constraint_name"),
    [
        ("23503", "saved_properties_property_id_fkey"),
        ("23503", "saved_properties_user_id_fkey"),
        ("23505", "saved_properties_pkey"),
        ("23505", None),
    ],
)
def test_save_property_does_not_treat_unrelated_integrity_error_as_duplicate(
    authenticated_client, monkeypatch, sqlstate, constraint_name
):
    """Verify that unrelated IntegrityErrors roll back and are not HTTP 409."""

    _, current_user, db = authenticated_client
    error_client = TestClient(app, raise_server_exceptions=False)

    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "get_saved_property",
        MagicMock(return_value=None),
    )
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "save_property",
        MagicMock(
            side_effect=make_integrity_error(
                sqlstate=sqlstate,
                constraint_name=constraint_name,
            )
        ),
    )

    response = error_client.post("/api/v1/saved-properties/2077/")

    assert response.status_code == 500
    assert "Property is already saved" not in response.text
    db.rollback.assert_called_once()


def test_remove_saved_property_deletes_saved_property(
    authenticated_client, monkeypatch
):
    """Verify that a saved property can be removed successfully."""

    test_client, current_user, db = authenticated_client

    mock_remove = MagicMock(return_value=True)
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "remove_saved_property",
        mock_remove,
    )

    response = test_client.delete("/api/v1/saved-properties/2077/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Property removed from saved properties successfully"
    }
    mock_remove.assert_called_once_with(
        db=db,
        user_id=current_user.id,
        property_id=2077,
    )


def test_remove_saved_property_rejects_nonexistent_record(
    authenticated_client, monkeypatch
):
    """Verify that deleting a missing saved property returns HTTP 404."""

    test_client, current_user, db = authenticated_client

    mock_remove = MagicMock(return_value=False)
    monkeypatch.setattr(
        saved_properties.saved_property_service,
        "remove_saved_property",
        mock_remove,
    )

    response = test_client.delete("/api/v1/saved-properties/9999/")

    assert response.status_code == 404
    assert response.json()["detail"] == "Saved property not found"
    mock_remove.assert_called_once_with(
        db=db,
        user_id=current_user.id,
        property_id=9999,
    )
