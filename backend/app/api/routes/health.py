"""
Health-check routes for the PropIntel API.

Provides endpoints for checking the availability of the backend service.
"""

from fastapi import APIRouter

router = APIRouter()

@router.get("/", tags=["Health"])
def health_check():
    """
    Check whether the PropIntel API is running.

    Returns:
        dict: A status message confirming that the API is operational.
    """
    return {
        "status": "success",
        "message": "PropIntel API is running."
    }