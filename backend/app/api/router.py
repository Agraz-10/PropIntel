"""
Central API router for the PropIntel backend.

Combines individual route modules into one application router.
"""

from fastapi import APIRouter

from app.api.routes import database, health

api_router = APIRouter()

# Register health-check endpoints.
api_router.include_router(
    health.router,
    prefix="/health",
)
