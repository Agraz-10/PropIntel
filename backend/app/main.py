"""
Main entry point for the PropIntel backend application.

Initialises the FastAPI application and defines the root health-check endpoint.
"""

from fastapi import FastAPI
from app.api.router import api_router

app = FastAPI(
    title = "PropIntel API",
    description = "Backend API for the PropIntel real estate platform.",
    version = "1.0.0"
)

#Register all API routes under the versioned API prefix.
app.include_router(
    api_router,
    prefix="/api/v1"
)