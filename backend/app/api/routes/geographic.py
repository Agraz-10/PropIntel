"""
Geographic analysis routes for the PropIntel API.

Provides district-level price statistics
and property location data for map visualisation.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.geographic import (
    DistrictPriceAnalysisResponse,
    PropertyMapResponse,
)
from app.services.geographic_service import (
    get_district_price_analysis,
    get_properties_for_map,
)

router = APIRouter()


@router.get(
    "/district-prices/",
    response_model=list[DistrictPriceAnalysisResponse],
    tags=["Geographic Analysis"],
)
def read_district_price_analysis(
    db: Session = Depends(get_db),
):
    """
    Retrieve property price statistics grouped by district.

    Args:
        db: Database session.

    Returns:
        District-level property price statistics.
    """

    return get_district_price_analysis(db)


@router.get(
    "/properties/",
    response_model=list[PropertyMapResponse],
    tags=["Geographic Analysis"],
)
def read_properties_for_map(
    limit: int = Query(default=1000, ge=1, le=5000),
    db: Session = Depends(get_db),
):
    """
    Retrieve property listings with valid geographic coordinates.

    Args:
        limit: Maximum number of property records to return.
        db: Database session.

    Returns:
        Property records containing latitude and longitude.
    """

    return get_properties_for_map(
        db=db,
        limit=limit,
    )