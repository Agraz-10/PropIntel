"""
Service for managing user-saved properties.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.property import Property
from app.models.saved_property import SavedProperty

DUPLICATE_SAVED_PROPERTY_CONSTRAINT = "uq_user_saved_property"
POSTGRES_UNIQUE_VIOLATION = "23505"


def is_duplicate_saved_property_error(exc: IntegrityError) -> bool:
    """Return True if exc violates the duplicate saved-property constraint."""

    orig = exc.orig
    if orig is None:
        return False

    sqlstate = getattr(orig, "sqlstate", None)
    constraint_name = getattr(
        getattr(orig, "diag", None),
        "constraint_name",
        None,
    )

    return (
        sqlstate == POSTGRES_UNIQUE_VIOLATION
        and constraint_name == DUPLICATE_SAVED_PROPERTY_CONSTRAINT
    )


def get_saved_property(
    db: Session,
    user_id: int,
    property_id: int,
) -> SavedProperty | None:
    """Retrieve a specific saved property record for a user."""

    statement = select(SavedProperty).where(
        SavedProperty.user_id == user_id,
        SavedProperty.property_id == property_id,
    )

    return db.scalar(statement)


def save_property(
    db: Session,
    user_id: int,
    property_id: int,
) -> SavedProperty | None:
    """
    Save a property for a user.

    Returns None if the property does not exist.
    Returns the existing record if already saved.
    """

    property_record = db.get(Property, property_id)

    if property_record is None:
        return None

    existing_saved_property = get_saved_property(
        db=db,
        user_id=user_id,
        property_id=property_id,
    )

    if existing_saved_property:
        return existing_saved_property

    saved_property = SavedProperty(
        user_id=user_id,
        property_id=property_id,
    )

    db.add(saved_property)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    db.refresh(saved_property)

    return saved_property


def get_saved_properties(
    db: Session,
    user_id: int,
) -> list[SavedProperty]:
    """Retrieve all properties saved by a user."""

    statement = (
        select(SavedProperty)
        .where(SavedProperty.user_id == user_id)
        .order_by(SavedProperty.created_at.desc())
    )

    return list(db.scalars(statement).all())


def remove_saved_property(
    db: Session,
    user_id: int,
    property_id: int,
) -> bool:
    """
    Remove a saved property belonging to a user.

    Returns True if removed, otherwise False.
    """

    saved_property = get_saved_property(
        db=db,
        user_id=user_id,
        property_id=property_id,
    )

    if saved_property is None:
        return False

    db.delete(saved_property)
    db.commit()

    return True
