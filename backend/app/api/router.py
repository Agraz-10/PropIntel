
"""
Central API router for the PropIntel backend.

Combines individual route modules into one application router.
"""

from fastapi import APIRouter

from app.api.routes import (
    auth,
    comparison,
    database,
    geographic,
    health,
    price_analysis,
    properties,
    recommendations,
    saved_properties,
)

api_router = APIRouter()

# Register health-check endpoints.
api_router.include_router(
    health.router,
    prefix="/health",
)

# Register database health-check endpoints.
api_router.include_router(
    database.router,
    prefix="/database",
)

# Register property-related endpoints.
api_router.include_router(
    properties.router,
    prefix="/properties",
)

# Register price analysis endpoints.
api_router.include_router(
    price_analysis.router,
    prefix="/price-analysis",
)

# Register property recommendation endpoints.
api_router.include_router(
    recommendations.router,
    prefix="/recommendations",
)

# Register property comparison endpoints.
api_router.include_router(
    comparison.router,
    prefix="/properties/compare",
)

# Register geographic endpoints.
api_router.include_router(
    geographic.router,
    prefix="/geographic",
)

# Register authentication endpoints.
api_router.include_router(
    auth.router,
    prefix="/auth",
)

# Register saved-property endpoints.
api_router.include_router(
    saved_properties.router,
    prefix="/saved-properties",
)
