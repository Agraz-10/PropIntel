"""
Price analysis service for PropIntel.

Calculates median asking price per aana for property listings.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.property import Property


def get_price_baseline(db: Session) -> list[dict]:
    """
    Calculate median price per aana by district and property type.

    Only positive price-per-aana values are included.

    Args:
        db: Database session.

    Returns:
        A list containing district, property type,
        median price per aana, and listing count.
    """

    statement = (
        select(
            Property.district,
            Property.type.label("property_type"),
            func.percentile_cont(0.5)
            .within_group(Property.price_per_aana)
            .label("median_price_per_aana"),
            func.count(Property.id).label("listing_count"),
        )
        .where(
            Property.price_per_aana.is_not(None),
            Property.price_per_aana > 0,
            Property.district.is_not(None),
        )
        .group_by(
            Property.district,
            Property.type,
        )
        .order_by(
            Property.district,
            Property.type,
        )
    )

    results = db.execute(statement).all()

    return [
        {
            "district": row.district,
            "property_type": row.property_type,
            "median_price_per_aana": float(row.median_price_per_aana),
            "listing_count": row.listing_count,
        }
        for row in results
    ]
