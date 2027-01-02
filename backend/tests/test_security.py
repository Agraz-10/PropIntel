"""
Tests for PropIntel password security utilities.
"""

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