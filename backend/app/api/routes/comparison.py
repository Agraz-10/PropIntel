"""
Comparison routes for the PropIntel API.

Provides endpoints for comparing multiple property listings.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.comparison import PropertyComparisonResponse
from app.services.comparison_service import compare_properties

router = APIRouter()


@router.get(
    "/",
    response_model=list[PropertyComparisonResponse],
    tags=["Property Comparison"],
)
def read_property_comparison(
    ids: list[int] = Query(..., min_length=2, max_length=5),
    db: Session = Depends(get_db),
):
    """
    Compare multiple property listings.

    Args:
        ids: IDs of the properties to compare.
        db: Database session.

    Returns:
        A list of matching property records.
    """

    if len(set(ids)) != len(ids):
        raise HTTPException(
            status_code=400,
            detail="Duplicate property IDs are not allowed.",
        )

    properties = compare_properties(
        db=db,
        property_ids=ids,
    )

    if len(properties) != len(ids):
        raise HTTPException(
            status_code=404,
            detail="One or more properties were not found.",
        )

    return properties