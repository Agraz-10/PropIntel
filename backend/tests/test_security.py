"""
Tests for PropIntel password security utilities.
"""

from datetime import timedelta

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

from app.core.security import hash_password, verify_password


def test_hash_password_returns_hashed_value():
    """Verify that password hashing returns a different value."""

    password = "SecurePassword123!"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert hashed_password.startswith("$argon2")


def test_hash_password_generates_different_hashes():
    """Verify that hashing the same password generates unique hashes."""

    password = "SecurePassword123!"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash


def test_verify_password_returns_true_for_correct_password():
    """Verify that the correct password passes verification."""

    password = "SecurePassword123!"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_verify_password_returns_false_for_incorrect_password():
    """Verify that an incorrect password fails verification."""

    password = "SecurePassword123!"
    hashed_password = hash_password(password)

    assert verify_password("WrongPassword123!", hashed_password) is False


def test_create_access_token_returns_token():
    """Verify that JWT creation returns an encoded token."""

    token = create_access_token(data={"sub": "test@example.com"})

    assert isinstance(token, str)
    assert len(token) > 0


def test_decode_access_token_returns_payload():
    """Verify that a valid JWT can be decoded."""

    token = create_access_token(data={"sub": "test@example.com"})

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "test@example.com"
    assert "exp" in payload


def test_decode_access_token_rejects_invalid_token():
    """Verify that an invalid JWT is rejected."""

    payload = decode_access_token("invalid.token.value")

    assert payload is None


def test_decode_access_token_rejects_expired_token():
    """Verify that an expired JWT is rejected."""

    token = create_access_token(
        data={"sub": "test@example.com"},
        expires_delta=timedelta(seconds=-1),
    )

    payload = decode_access_token(token)

    assert payload is None
