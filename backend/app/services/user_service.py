"""
User service for PropIntel.

Handles user registration and database operations.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:
    """
    Retrieve a user by email address.

    Args:
        db: Database session.
        email: User email address.

    Returns:
        User record if found; otherwise None.
    """

    statement = select(User).where(User.email == email.lower())

    return db.scalar(statement)


def create_user(
    db: Session,
    user_data: UserCreate,
) -> User:
    """
    Create a new user account.

    Args:
        db: Database session.
        user_data: Validated user registration details.

    Returns:
        The newly created user record.
    """

    user = User(
        full_name=user_data.full_name.strip(),
        email=str(user_data.email).lower(),
        password_hash=hash_password(user_data.password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """
    Authenticate a user using their email and password.

    Args:
        db: Database session.
        email: User email address.
        password: Plain-text password supplied during login.

    Returns:
        Authenticated user if credentials are valid;
        otherwise None.
    """

    user = get_user_by_email(
        db=db,
        email=email,
    )

    if user is None:
        return None

    if not verify_password(
        password,
        user.password_hash,
    ):
        return None

    if not user.is_active:
        return None

    return user
