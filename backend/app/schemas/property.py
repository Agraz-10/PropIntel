"""
Pydantic schemas for property listings.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict


class PropertyResponse(BaseModel):
    """
    Schema for returning property information through the API.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    url: str
    title: str
    type: str

    address: str | None = None
    price_text: str | None = None
    area_text: str | None = None

    floors: float | None = None
    road_ft: float | None = None
    rooms: float | None = None
    bathrooms: float | None = None

    listed: date | None = None

    district: str | None = None
    locality: str | None = None
    city: str | None = None

    price_npr: int | None = None
    area_aana: float | None = None
    price_per_aana: int | None = None

    lat: float | None = None
    lon: float | None = None