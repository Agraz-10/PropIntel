"""
Pydantic schemas for geographic property analysis.
"""

from pydantic import BaseModel, ConfigDict


class DistrictPriceAnalysisResponse(BaseModel):
    """
    Schema for returning property price statistics by district.
    """

    model_config = ConfigDict(from_attributes=True)

    district: str
    property_count: int
    median_price_per_aana: float | None = None
    average_price_per_aana: float | None = None


class PropertyMapResponse(BaseModel):
    """
    Schema for returning property location data for map visualisation.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    type: str
    district: str | None = None
    locality: str | None = None
    price_npr: int | None = None
    area_aana: float | None = None
    lat: float
    lon: float