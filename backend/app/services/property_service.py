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
    property_type: str | None = None,
    district: str | None = None,
    locality: str | None = None,
) -> list[Property]:
    """
    Retrieve property listings with pagination and optional filtering.

    Args:
        db: Database session.
        skip: Number of records to skip.
        limit: Maximum number of records to return.
        property_type: Optional property type filter.
        district: Optional district filter.

    Returns:
        A list of property records.
    """

    statement = select(Property)

    if property_type:
        statement = statement.where(Property.type.ilike(property_type))

    if district:
        statement = statement.where(Property.district.ilike(district))

    if locality:
        statement = statement.where(Property.locality.ilike(locality))

    statement = statement.order_by(Property.id).offset(skip).limit(limit)

    return list(db.scalars(statement).all())
