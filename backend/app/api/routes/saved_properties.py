"""
Saved properties API routes for the PropIntel backend.

Handles saving, retrieving, and removing properties
from the authenticated user's saved property collection.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.saved_property import (
    SavedPropertyActionResponse,
    SavedPropertyMessageResponse,
    SavedPropertyResponse,
)
from app.services import saved_property_service

router = APIRouter()


@router.get(
    "/",
    response_model=list[SavedPropertyResponse],
    tags=["Saved Properties"],
)
def get_saved_properties(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all saved properties for the authenticated user."""

    return saved_property_service.get_saved_properties(
        db=db,
        user_id=current_user.id,
    )


@router.post(
    "/{property_id}/",
    response_model=SavedPropertyActionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Saved Properties"],
)
def save_property(
    property_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Save a property for the authenticated user."""

    existing_saved_property = saved_property_service.get_saved_property(
        db=db,
        user_id=current_user.id,
        property_id=property_id,
    )

    if existing_saved_property is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Property is already saved",
        )

    try:
        saved_property = saved_property_service.save_property(
            db=db,
            user_id=current_user.id,
            property_id=property_id,
        )
    except IntegrityError as exc:
        db.rollback()

        if saved_property_service.is_duplicate_saved_property_error(exc):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Property is already saved",
            ) from None

        raise

    if saved_property is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found",
        )

    return {
        "message": "Property saved successfully",
        "saved_property": saved_property,
    }


@router.delete(
    "/{property_id}/",
    response_model=SavedPropertyMessageResponse,
    tags=["Saved Properties"],
)
def remove_saved_property(
    property_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a saved property for the authenticated user."""

    removed = saved_property_service.remove_saved_property(
        db=db,
        user_id=current_user.id,
        property_id=property_id,
    )

    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved property not found",
        )

    return {
        "message": "Property removed from saved properties successfully"
    }
