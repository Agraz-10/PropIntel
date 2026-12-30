"""
Tests for the FastAPI database session dependency.
"""

from unittest.mock import MagicMock

from app.db import dependencies


def test_get_db():
    """Verify that the database session is provided and closed."""

    mock_db = MagicMock()

    dependencies.SessionLocal = (
        lambda: mock_db
    )  # Mock the SessionLocal to return our mock_db

    db_generator = dependencies.get_db()

    db = next(db_generator)  # Get the database session from the generator

    assert db is mock_db  # Ensure the provided session is our mock

    db_generator.close()  # Close the generator to trigger the finally block

    mock_db.close.assert_called_once()  # Ensure that the close method was called on the mock session
