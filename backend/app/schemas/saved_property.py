"""
Pydantic schemas for saved properties.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SavedPropertyResponse(BaseModel):
    """Schema for returning a saved property record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    property_id: int
    created_at: datetime
