"""
Pydantic schemas for property comparison.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict


class PropertyComparisonResponse(BaseModel):
    """
    Schema for returning property details for comparison.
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

    rooms: float | None = None
    bathrooms: float | None = None
    floors: float | None = None

    listed: date | None = None