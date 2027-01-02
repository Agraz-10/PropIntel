"""
Pydantic schemas for property price analysis.
"""

from pydantic import BaseModel, ConfigDict


class PriceBaselineResponse(BaseModel):
    """
    Schema for returning median property price-per-aana baseline data.
    """

    model_config = ConfigDict(from_attributes=True)

    district: str | None = None
    property_type: str
    median_price_per_aana: float
    listing_count: int
