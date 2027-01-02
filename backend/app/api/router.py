"""
Central API router for the PropIntel backend.

Combines individual route modules into one application router.
"""

from fastapi import APIRouter

from app.api.routes import database, health, price_analysis, properties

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
