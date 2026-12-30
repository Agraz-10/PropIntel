"""
Application configuration for the PropIntel backend.

Loads environment variables and provides centralised settings
for the application.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Define application settings loaded from environment variables.

    Environment variables take priority over the default values.
    """

    APP_NAME: str = "PropIntel API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    #Database configuration
    DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

# Create a shared settings instance for the application.
settings = Settings()
