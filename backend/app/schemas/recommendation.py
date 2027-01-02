"""
Pydantic schemas for property recommendations.
"""

from pydantic import BaseModel, ConfigDict


class PropertyRecommendationResponse(BaseModel):
    """
    Schema for returning recommended property listings.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    type: str
    district: str | None = None
    locality: str | None = None
    price_npr: int | None = None
    area_aana: float | None = None
    price_per_aana: int | None = None
    similarity_score: float