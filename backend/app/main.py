"""
Main entry point for the PropIntel backend application.

Initialises the FastAPI application using centralized settings and registers the API routes.
"""

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend API for the PropIntel real estate platform.",
    version=settings.APP_VERSION,
)

# Register all API routes under the versioned API prefix.
app.include_router(api_router, prefix="/api/v1")
