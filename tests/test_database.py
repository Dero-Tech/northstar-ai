
"""Automated database and retrieval tests for NorthStar AI."""

import json

import pytest

from app.database import (
    get_connection,
    initialize_database,
)
from app.resource_repository import (
    get_all_resources,
    search_resources,
)
from scripts.seed_database import (
    seed_database,
    validate_resource,
    RESOURCE_PATH,
)


@pytest.fixture
def seeded_db(tmp_path):
    """Create an isolated database for each test."""
    db_path = tmp_path / "test.db"
    seed_database(RESOURCE_PATH, db_path)
    return db_path


def test_database_initialization(tmp_path):
    db_path = tmp_path / "test.db"
    initialize_database(db_path)

    connection = get_connection(db_path)

    try:
        table = connection.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table'
            AND name = 'resources'
        """).fetchone()

        assert table is not None

    finally:
        connection.close()


def test_resource_ingestion(seeded_db):
    resources = get_all_resources(seeded_db)
    assert len(resources) == 5


def test_duplicate_prevention(seeded_db):
    seed_database(RESOURCE_PATH, seeded_db)
    resources = get_all_resources(seeded_db)
    assert len(resources) == 5


def test_housing_search(seeded_db):
    results = search_resources(
        "housing", db_path=seeded_db
    )

    assert results
    assert results[0]["name"] == "Michigan 211"


def test_veteran_search(seeded_db):
    results = search_resources(
        "veteran counseling", db_path=seeded_db
    )

    names = [resource["name"] for resource in results]

    assert "Dearborn Vet Center" in names


def test_no_matching_resources(seeded_db):
    results = search_resources(
        "astronomy", db_path=seeded_db
    )

    assert results == []


def test_empty_search(seeded_db):
    with pytest.raises(ValueError):
        search_resources("", db_path=seeded_db)


def test_invalid_query_type(seeded_db):
    with pytest.raises(ValueError):
        search_resources(123, db_path=seeded_db)


def test_result_limit(seeded_db):
    results = search_resources(
        "Michigan", limit=1, db_path=seeded_db
    )

    assert len(results) == 1


def test_missing_required_field():
    with pytest.raises(ValueError):
        validate_resource({"name": "Incomplete resource"})


def test_inactive_resource_excluded(seeded_db):
    connection = get_connection(seeded_db)

    try:
        connection.execute("""
            UPDATE resources
            SET is_active = 0
            WHERE name = ?
        """, ("Michigan 211",))

        connection.commit()

    finally:
        connection.close()

    results = search_resources(
        "housing", db_path=seeded_db
    )

    assert results == []
    assert len(get_all_resources(seeded_db)) == 4


def test_invalid_dataset_rejected(tmp_path):
    resource_path = tmp_path / "invalid.json"
    db_path = tmp_path / "test.db"

    resource_path.write_text(
        json.dumps([{"name": "Invalid resource"}]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        seed_database(resource_path, db_path)

    assert not db_path.exists()
