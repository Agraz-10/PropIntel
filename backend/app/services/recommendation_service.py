"""
Recommendation service for PropIntel.

Finds similar property listings using content-based filtering.
"""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.property import Property

def get_property_recommendations(
    db: Session,
    property_id: int,
    limit: int = 5,
) -> list[dict]:
    """
    Find properties similar to a selected property.

    Args:
        db: Database session.
        property_id: ID of the selected property.
        limit: Maximum number of recommendations.

    Returns:
        A list of recommended properties with similarity scores.
    """

    selected_property = db.get(Property, property_id)

    if selected_property is None:
        return []

    statement = (
        select(Property)
        .where(
            Property.id != property_id,
            Property.type == selected_property.type,
            or_(
                Property.district == selected_property.district,
                Property.locality == selected_property.locality,
            ),
        )
    )

    properties = db.scalars(statement).all()

    recommendations = []

    for property_item in properties:
        similarity_score = 0.0

        if (
            selected_property.district
            and property_item.district
            and selected_property.district.lower()
            == property_item.district.lower()
        ):
            similarity_score += 30

        if (
            selected_property.locality
            and property_item.locality
            and selected_property.locality.lower()
            == property_item.locality.lower()
        ):
            similarity_score += 30

        if (
            selected_property.price_npr
            and property_item.price_npr
            and selected_property.price_npr > 0
        ):
            price_difference = abs(
                selected_property.price_npr - property_item.price_npr
            ) / selected_property.price_npr

            similarity_score += max(0, 20 * (1 - price_difference))

        if (
            selected_property.area_aana
            and property_item.area_aana
            and selected_property.area_aana > 0
        ):
            area_difference = abs(
                selected_property.area_aana - property_item.area_aana
            ) / selected_property.area_aana

            similarity_score += max(0, 20 * (1 - area_difference))

        if similarity_score > 0:
            recommendations.append(
                {
                    "id": property_item.id,
                    "title": property_item.title,
                    "type": property_item.type,
                    "district": property_item.district,
                    "locality": property_item.locality,
                    "price_npr": property_item.price_npr,
                    "area_aana": property_item.area_aana,
                    "price_per_aana": property_item.price_per_aana,
                    "similarity_score": round(similarity_score, 2),
                }
            )

    recommendations.sort(
        key=lambda item: item["similarity_score"],
        reverse=True,
    )

    return recommendations[:limit]