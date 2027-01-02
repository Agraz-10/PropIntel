"""
API tests for PropIntel user registration and login.
"""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.main import app
from app.db.dependencies import get_db
from app.api.routes import auth


client = TestClient(app)


def override_get_db():
    """Provide a mock database session for API tests."""
    yield MagicMock()


app.dependency_overrides[get_db] = override_get_db


# User registration tests

def test_register_user_returns_created_user(monkeypatch):
    """Verify that a new user can register successfully."""

    expected_user = SimpleNamespace(
        id=1,
        full_name="Test User",
        email="test@example.com",
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )

    monkeypatch.setattr(
        auth,
        "get_user_by_email",
        lambda db, email: None,
    )

    monkeypatch.setattr(
        auth,
        "create_user",
        lambda db, user_data: expected_user,
    )

    response = client.post(
        "/api/v1/auth/register/",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
    assert response.json()["full_name"] == "Test User"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_register_user_rejects_duplicate_email(monkeypatch):
    """Verify that an existing email returns HTTP 409."""

    existing_user = SimpleNamespace(
        id=1,
        email="test@example.com",
    )

    monkeypatch.setattr(
        auth,
        "get_user_by_email",
        lambda db, email: existing_user,
    )

    response = client.post(
        "/api/v1/auth/register/",
        json={
            "full_name": "Another User",
            "email": "test@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_register_user_rejects_invalid_email():
    """Verify that an invalid email returns HTTP 422."""

    response = client.post(
        "/api/v1/auth/register/",
        json={
            "full_name": "Test User",
            "email": "invalid-email",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 422


def test_register_user_rejects_short_password():
    """Verify that a password shorter than eight characters is rejected."""

    response = client.post(
        "/api/v1/auth/register/",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_register_user_rejects_short_full_name():
    """Verify that a full name shorter than two characters is rejected."""

    response = client.post(
        "/api/v1/auth/register/",
        json={
            "full_name": "A",
            "email": "test@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 422


# User login tests

def test_login_user_returns_access_token(monkeypatch):
    """Verify that valid credentials return a JWT access token."""

    expected_user = SimpleNamespace(
        id=1,
        email="test@example.com",
        is_active=True,
    )

    monkeypatch.setattr(
        auth,
        "authenticate_user",
        lambda db, email, password: expected_user,
    )

    monkeypatch.setattr(
        auth,
        "create_access_token",
        lambda data: "test-access-token",
    )

    response = client.post(
        "/api/v1/auth/login/",
        data={
            "username": "test@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "test-access-token"
    assert response.json()["token_type"] == "bearer"


def test_login_user_rejects_incorrect_password(monkeypatch):
    """Verify that incorrect credentials return HTTP 401."""

    monkeypatch.setattr(
        auth,
        "authenticate_user",
        lambda db, email, password: None,
    )

    response = client.post(
        "/api/v1/auth/login/",
        data={
            "username": "test@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_user_rejects_nonexistent_email(monkeypatch):
    """Verify that an unknown email returns HTTP 401."""

    monkeypatch.setattr(
        auth,
        "authenticate_user",
        lambda db, email, password: None,
    )

    response = client.post(
        "/api/v1/auth/login/",
        data={
            "username": "unknown@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_user_rejects_invalid_email(monkeypatch):
    """Verify that an invalid email returns HTTP 401 via OAuth2 form login."""

    called = {}

    def fake_authenticate_user(db, email, password):
        called["email"] = email
        called["password"] = password
        return None

    monkeypatch.setattr(
        auth,
        "authenticate_user",
        fake_authenticate_user,
    )

    response = client.post(
        "/api/v1/auth/login/",
        data={
            "username": "invalid-email",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."
    assert called == {
        "email": "invalid-email",
        "password": "SecurePassword123!",
    }


def test_login_user_rejects_inactive_account(monkeypatch):
    """Verify that an inactive account cannot log in."""

    monkeypatch.setattr(
        auth,
        "authenticate_user",
        lambda db, email, password: None,
    )

    response = client.post(
        "/api/v1/auth/login/",
        data={
            "username": "inactive@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."
