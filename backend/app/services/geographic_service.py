"""
Geographic analysis service for PropIntel.

Provides district-level property price statistics
and property location data for map visualisation.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.property import Property


def get_district_price_analysis(db: Session) -> list[dict]:
    """
    Calculate property price statistics for each district.

    Returns:
        District-level property counts, median prices,
        and average prices per aana.
    """

    statement = (
        select(
            Property.district,
            func.count(Property.id).label("property_count"),
            func.percentile_cont(0.5)
            .within_group(Property.price_per_aana)
            .label("median_price_per_aana"),
            func.avg(Property.price_per_aana).label(
                "average_price_per_aana"
            ),
        )
        .where(
            Property.district.is_not(None),
            Property.price_per_aana.is_not(None),
            Property.price_per_aana > 0,
        )
        .group_by(Property.district)
        .order_by(Property.district)
    )

    results = db.execute(statement).all()

    return [
        {
            "district": row.district,
            "property_count": row.property_count,
            "median_price_per_aana": float(row.median_price_per_aana),
            "average_price_per_aana": float(row.average_price_per_aana),
        }
        for row in results
    ]


def get_properties_for_map(
    db: Session,
    limit: int = 1000,
) -> list[Property]:
    """
    Retrieve property listings with valid geographic coordinates.

    Args:
        db: Database session.
        limit: Maximum number of properties to return.

    Returns:
        Property records containing valid latitude and longitude.
    """

    statement = (
        select(Property)
        .where(
            Property.lat.is_not(None),
            Property.lon.is_not(None),
            Property.lat.between(-90, 90),
            Property.lon.between(-180, 180),
        )
        .order_by(Property.id)
        .limit(limit)
    )

    return list(db.scalars(statement).all())