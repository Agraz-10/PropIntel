"""
Tests for the PropIntel application configuration.
"""

from app.core.config import Settings


def test_default_application_settings():
    """Verify that the application uses the expected default settings."""
    settings = Settings(_env_file=None)

    assert settings.APP_NAME == "PropIntel API"
    assert settings.APP_VERSION == "1.0.0"
    assert settings.DEBUG is True
