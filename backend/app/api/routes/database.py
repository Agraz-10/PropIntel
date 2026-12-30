"""
Database health-check endpoint for PropIntel.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.dependencies import get_db

router = APIRouter()


@router.get("/", tags=["Database"])
def check_database(db: Session = Depends(get_db)):
    """
    Check whether the application can communicate with PostgreSQL.
    """

    db.execute(
        text("SELECT 1")
    )  # Execute a simple query to check the database connection

    return {
        "status": "success",
        "message": "Database connection is working",
    }
