"""
Recommendation routes for the PropIntel API.

Provides endpoints for retrieving similar property listings.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.recommendation import PropertyRecommendationResponse
from app.services.recommendation_service import get_property_recommendations

router = APIRouter()


@router.get(
    "/{property_id}/",
    response_model=list[PropertyRecommendationResponse],
    tags=["Recommendations"],
)
def read_property_recommendations(
    property_id: int,
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    """
    Retrieve properties similar to a selected property.

    Args:
        property_id: ID of the selected property.
        limit: Maximum number of recommendations.
        db: Database session.

    Returns:
        A list of similar property listings.
    """

    recommendations = get_property_recommendations(
        db=db,
        property_id=property_id,
        limit=limit,
    )

    if not recommendations:
        raise HTTPException(
            status_code=404,
            detail="Property not found or no similar properties available.",
        )

    return recommendations