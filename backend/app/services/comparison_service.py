"""
Comparison service for PropIntel.

Retrieves selected property listings for side-by-side comparison.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.property import Property


def compare_properties(
    db: Session,
    property_ids: list[int],
) -> list[Property]:
    """
    Retrieve multiple properties for comparison.

    Args:
        db: Database session.
        property_ids: IDs of the properties to compare.

    Returns:
        A list of matching property records.
    """

    statement = (
        select(Property)
        .where(Property.id.in_(property_ids))
        .order_by(Property.id)
    )

    return list(db.scalars(statement).all())