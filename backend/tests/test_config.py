"""
Tests for the PropIntel application configuration.
"""

from app.core.config import Settings


def test_default_application_settings():
    """Verify that the application uses the expected default settings."""
    settings = Settings(
        _env_file=None,
        DATABASE_URL="postgresql+psycopg://test:test@localhost:5432/test_db",  # Provide a test database URL for testing
        SECRET_KEY="test-secret-key-for-unit-tests",  # Provide a test secret key for unit tests
    )

    assert settings.APP_NAME == "PropIntel API"
    assert settings.APP_VERSION == "1.0.0"
    assert settings.DEBUG is True
    assert settings.DATABASE_URL == (
        "postgresql+psycopg://test:test@localhost:5432/test_db"
    )
