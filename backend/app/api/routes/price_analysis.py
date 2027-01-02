"""
Price analysis routes for the PropIntel API.

Provides endpoints for property price baseline analysis.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.price_analysis import PriceBaselineResponse
from app.services.price_analysis_service import get_price_baseline

router = APIRouter()


@router.get(
    "/baseline/",
    response_model=list[PriceBaselineResponse],
    tags=["Price Analysis"],
)
def read_price_baseline(
    db: Session = Depends(get_db),
):
    """
    Retrieve median asking price per aana by district and property type.

    Args:
        db: Database session.

    Returns:
        Median price baseline records.
    """

    return get_price_baseline(db)
