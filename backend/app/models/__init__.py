"""
Database models for PropIntel.
"""

from app.models.property import Property
from app.models.saved_property import SavedProperty
from app.models.user import User

__all__ = ["User", "Property", "SavedProperty"]