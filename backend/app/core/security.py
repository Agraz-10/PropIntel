"""
Security utilities for PropIntel authentication.

Provides secure password hashing and verification.
"""

from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Hash a plain-text password using the recommended algorithm.

    Args:
        password: Plain-text password.

    Returns:
        Securely hashed password.
    """

    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a plain-text password against its stored hash.

    Args:
        plain_password: Password entered by the user.
        hashed_password: Previously stored password hash.

    Returns:
        True if the password matches; otherwise False.
    """

    return password_hash.verify(
        plain_password,
        hashed_password,
    )