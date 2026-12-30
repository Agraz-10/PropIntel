
"""
Property dataset import service for PropIntel.

Loads cleaned property listings from a CSV file
and inserts them into the PostgreSQL database.
"""

import csv
from datetime import date
from pathlib import Path

from sqlalchemy import insert

from app.db.session import engine
from app.models.property import Property


# Project root is the parent directory of backend.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Location of the cleaned property dataset.
DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "property_listings_processed.csv"
)

BATCH_SIZE = 1000


def convert_optional_float(value: str) -> float | None:
    """Convert a CSV value into a float or None."""

    return float(value) if value.strip() else None


def convert_optional_int(value: str) -> int | None:
    """Convert a CSV value into an integer or None."""

    return int(value) if value.strip() else None


def import_properties() -> int:
    """
    Import cleaned property listings into PostgreSQL.

    Returns:
        Number of successfully imported property records.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Property dataset not found: {DATASET_PATH}"
        )

    imported_count = 0
    batch = []

    with DATASET_PATH.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        required_columns = {
            "source",
            "url",
            "title",
            "type",
            "price_text",
            "area_text",
            "listed",
            "price_npr",
            "area_aana",
            "price_per_aana",
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                "Dataset is missing required columns."
            )

        with engine.begin() as connection:

            for row_number, row in enumerate(reader, start=2):

                try:
                    property_data = {
                        "source": row["source"].strip(),
                        "url": row["url"].strip(),
                        "title": row["title"].strip(),
                        "type": row["type"].strip(),
                        "address": row["address"].strip() or None,
                        "price_text": row["price_text"].strip() or None,
                        "area_text": row["area_text"].strip() or None,
                        "floors": convert_optional_float(row["floors"]),
                        "road_ft": convert_optional_float(row["road_ft"]),
                        "rooms": convert_optional_float(row["rooms"]),
                        "bathrooms": convert_optional_float(row["bathrooms"]),
                        "listed": date.fromisoformat(row["listed"]),
                        "district": row["district"].strip() or None,
                        "locality": row["locality"].strip() or None,
                        "city": row["city"].strip() or None,
                        "price_npr": int(row["price_npr"]),
                        "area_aana": float(row["area_aana"]),
                        "price_per_aana": int(row["price_per_aana"]),
                        "lat": convert_optional_float(row["lat"]),
                        "lon": convert_optional_float(row["lon"]),
                    }

                except (ValueError, TypeError) as error:
                    raise ValueError(
                        f"Invalid data at CSV row {row_number}: {error}"
                    ) from error

                batch.append(property_data)

                if len(batch) >= BATCH_SIZE:
                    connection.execute(
                        insert(Property),
                        batch,
                    )
                    imported_count += len(batch)
                    batch.clear()

            if batch:
                connection.execute(
                    insert(Property),
                    batch,
                )
                imported_count += len(batch)

    return imported_count
