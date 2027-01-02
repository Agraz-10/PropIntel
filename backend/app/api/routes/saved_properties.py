"""
Saved properties API routes for the PropIntel backend.

Handles saving, retrieving, and removing properties
from the authenticated user's saved property collection.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_current_user, get_db
from app.models.saved_property import SavedProperty
from app.models.property import Property
from app.models.user import User

router = APIRouter()


@router.get("/")
def get_saved_properties(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all saved properties for the authenticated user."""

    saved_properties = (
        db.query(SavedProperty)
        .filter(SavedProperty.user_id == current_user.id)
        .all()
    )

    return saved_properties


@router.post("/{property_id}", status_code=status.HTTP_201_CREATED)
def save_property(
    property_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Save a property for the authenticated user."""

    property_item = (
        db.query(Property)
        .filter(Property.id == property_id)
        .first()
    )

    if not property_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found",
        )

    existing_saved_property = (
        db.query(SavedProperty)
        .filter(
            SavedProperty.user_id == current_user.id,
            SavedProperty.property_id == property_id,
        )
        .first()
    )

    if existing_saved_property:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Property is already saved",
        )

    saved_property = SavedProperty(
        user_id=current_user.id,
        property_id=property_id,
    )

    db.add(saved_property)
    db.commit()
    db.refresh(saved_property)

    return {
        "message": "Property saved successfully",
        "saved_property": saved_property,
    }


@router.delete("/{property_id}")
def remove_saved_property(
    property_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a saved property for the authenticated user."""

    saved_property = (
        db.query(SavedProperty)
        .filter(
            SavedProperty.user_id == current_user.id,
            SavedProperty.property_id == property_id,
        )
        .first()
    )

    if not saved_property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved property not found",
        )

    db.delete(saved_property)
    db.commit()

    return {
        "message": "Property removed from saved properties successfully"
    }
