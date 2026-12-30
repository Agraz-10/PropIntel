"""
Database engine and session configuration for PropIntel.

Creates the SQLAlchemy engine and session factory
using the database URL from application settings.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# Create the database engine
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Create a reusable database session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)