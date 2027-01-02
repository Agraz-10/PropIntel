"""
Service for managing user-saved properties.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.property import Property
from app.models.saved_property import SavedProperty


def save_property(
    db: Session,
    user_id: int,
    property_id: int,
) -> SavedProperty | None:
    """
    Save a property for a user.

    Returns None if the property does not exist.
    """

    property_record = db.get(Property, property_id)

    if property_record is None:
        return None

    statement = select(SavedProperty).where(
        SavedProperty.user_id == user_id,
        SavedProperty.property_id == property_id,
    )

    existing_saved_property = db.scalar(statement)

    if existing_saved_property:
        return existing_saved_property

    saved_property = SavedProperty(
        user_id=user_id,
        property_id=property_id,
    )

    db.add(saved_property)
    db.commit()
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

    statement = select(SavedProperty).where(
        SavedProperty.user_id == user_id,
        SavedProperty.property_id == property_id,
    )

    saved_property = db.scalar(statement)

    if saved_property is None:
        return False

    db.delete(saved_property)
    db.commit()

    return True
