"""
Saved properties API routes for the PropIntel backend.

Handles saving, retrieving, and removing properties
from a user's saved property collection.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.saved_property import SavedProperty
from app.models.property import Property
from app.models.user import User

router = APIRouter()


@router.get("/{user_id}")
def get_saved_properties(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get all saved properties for a user."""

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    saved_properties = (
        db.query(SavedProperty)
        .filter(SavedProperty.user_id == user_id)
        .all()
    )

    return saved_properties


@router.post("/{user_id}/{property_id}", status_code=status.HTTP_201_CREATED)
def save_property(
    user_id: int,
    property_id: int,
    db: Session = Depends(get_db)
):
    """Save a property for a user."""

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    property_item = (
        db.query(Property)
        .filter(Property.id == property_id)
        .first()
    )

    if not property_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )

    existing_saved_property = (
        db.query(SavedProperty)
        .filter(
            SavedProperty.user_id == user_id,
            SavedProperty.property_id == property_id
        )
        .first()
    )

    if existing_saved_property:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Property is already saved"
        )

    saved_property = SavedProperty(
        user_id=user_id,
        property_id=property_id
    )

    db.add(saved_property)
    db.commit()
    db.refresh(saved_property)

    return {
        "message": "Property saved successfully",
        "saved_property": saved_property
    }


@router.delete("/{user_id}/{property_id}")
def remove_saved_property(
    user_id: int,
    property_id: int,
    db: Session = Depends(get_db)
):
    """Remove a saved property for a user."""

    saved_property = (
        db.query(SavedProperty)
        .filter(
            SavedProperty.user_id == user_id,
            SavedProperty.property_id == property_id
        )
        .first()
    )

    if not saved_property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved property not found"
        )

    db.delete(saved_property)
    db.commit()

    return {
        "message": "Property removed from saved properties successfully"
    }
