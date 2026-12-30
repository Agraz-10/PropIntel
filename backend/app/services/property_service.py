"""
Property service for PropIntel.

Handles database operations related to property listings.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.property import Property


def get_all_properties(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Property]:
    """
    Retrieve property listings with pagination.

    Args:
        db: Database session.
        skip: Number of records to skip.
        limit: Maximum number of records to return.

    Returns:
        A list of property records.
    """

    statement = (
        select(Property)
        .order_by(Property.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())