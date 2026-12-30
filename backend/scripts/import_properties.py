"""
Script to import the prepared property dataset into PostgreSQL.
"""

from app.services.property_import import import_properties


def main():
    """Run the property dataset import."""

    imported_count = import_properties()

    print(f"Successfully imported {imported_count} property records.")


if __name__ == "__main__":
    main()
