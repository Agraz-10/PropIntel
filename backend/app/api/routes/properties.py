"""
Property routes for the PropIntel API.

Provides endpoints for retrieving property listings.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.property import PropertyResponse
from app.services.property_service import get_all_properties

router = APIRouter()


@router.get(
    "/",
    response_model=list[PropertyResponse],
    tags=["Properties"],
)
def list_properties(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    property_type: str | None = Query(default=None),
    district: str | None = Query(default=None),
    locality: str | None = Query(default=None),
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    """
    Retrieve property listings with pagination and optional filtering.

    Args:
        skip: Number of records to skip.
        limit: Maximum number of records to return.
        property_type: Optional filter for property type.
        district: Optional filter for district.
        locality: Optional filter for locality.
        min_price: Optional minimum asking price in NPR.
        max_price: Optional maximum asking price in NPR.
        db: Database session.

    Returns:
        A list of property listings.
    """

    return get_all_properties(
        db=db,
        skip=skip,
        limit=limit,
        property_type=property_type,
        district=district,
        locality=locality,
        min_price=min_price,
        max_price=max_price,
    )
