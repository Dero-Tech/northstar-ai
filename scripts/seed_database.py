
"""Import healthcare resources into the NorthStar AI database."""

import json
from datetime import date
from pathlib import Path

from app.database import (
    BASE_DIR,
    DB_PATH,
    get_connection,
    initialize_database,
)

RESOURCE_PATH = BASE_DIR / "data" / "resources.json"

REQUIRED_FIELDS = (
    "name",
    "organization",
    "category",
    "description",
    "eligibility",
    "location",
    "website",
    "source_url",
    "verified_at",
)


def validate_resource(resource):
    """Validate required resource fields."""

    if not isinstance(resource, dict):
        raise ValueError("Resource must be a dictionary.")

    for field in REQUIRED_FIELDS:
        value = resource.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing or invalid field: {field}")

    for field in ("website", "source_url"):
        if not resource[field].startswith("https://"):
            raise ValueError(f"Invalid HTTPS URL: {field}")

    date.fromisoformat(resource["verified_at"])

    if resource.get("is_active", 1) not in (0, 1):
        raise ValueError("is_active must be 0 or 1.")

    phone = resource.get("phone")

    if phone is not None and not isinstance(phone, str):
        raise ValueError("Phone must be a string or null.")


def seed_database(resource_path=RESOURCE_PATH, db_path=DB_PATH):
    """Load validated JSON resources into SQLite."""

    with Path(resource_path).open(encoding="utf-8") as file:
        resources = json.load(file)

    if not isinstance(resources, list):
        raise ValueError("Resource dataset must be a list.")

    for resource in resources:
        validate_resource(resource)

    initialize_database(db_path)
    connection = get_connection(db_path)

    try:
        with connection:
            for resource in resources:
                connection.execute("""
                    INSERT INTO resources (
                        name, organization, category,
                        description, eligibility, location,
                        phone, website, source_url,
                        verified_at, is_active
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

                    ON CONFLICT(name, organization, location)
                    DO UPDATE SET
                        category = excluded.category,
                        description = excluded.description,
                        eligibility = excluded.eligibility,
                        phone = excluded.phone,
                        website = excluded.website,
                        source_url = excluded.source_url,
                        verified_at = excluded.verified_at,
                        is_active = excluded.is_active
                """, (
                    resource["name"],
                    resource["organization"],
                    resource["category"],
                    resource["description"],
                    resource["eligibility"],
                    resource["location"],
                    resource.get("phone"),
                    resource["website"],
                    resource["source_url"],
                    resource["verified_at"],
                    resource.get("is_active", 1),
                ))

    finally:
        connection.close()

    return len(resources)


if __name__ == "__main__":
    count = seed_database()
    print(f"Successfully processed {count} resources.")
