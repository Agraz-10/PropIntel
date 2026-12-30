"""
Property database model for PropIntel.

Defines the structure of property listings imported
from the prepared Nepal property dataset.
"""

from datetime import date
from sqlalchemy import BigInteger, Date, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Property(Base):
    """
    Represents a property listing in PropIntel.
    """

    __tablename__ = "properties"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    price_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    area_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    floors: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    road_ft: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    rooms: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    bathrooms: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    listed: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    district: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    locality: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
        index=True,
    )

    city: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    price_npr: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    area_aana: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    price_per_aana: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    lat: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    lon: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
