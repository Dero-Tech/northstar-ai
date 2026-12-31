"""Automated API tests for NorthStar AI."""

import sqlite3
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


@pytest.fixture
def sample_resource():
    return {
        "id": 1,
        "name": "Michigan 211",
        "organization": "Michigan 211",
        "category": "community_assistance",
        "description": "Housing and community referrals.",
        "eligibility": "Michigan residents",
        "location": "Michigan",
        "phone": "211",
        "website": "https://mi211.org/",
        "source_url": "https://mi211.org/",
        "verified_at": "2026-12-29",
        "is_active": True,
    }


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "NorthStar AI"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "northstar-ai"


def test_list_resources(sample_resource):
    with patch(
        "app.main.get_all_resources",
        return_value=[sample_resource],
    ):
        response = client.get("/resources")

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Michigan 211"


def test_inactive_resources_excluded(sample_resource):
    inactive = {
        **sample_resource,
        "id": 2,
        "is_active": False,
    }

    with patch(
        "app.main.get_all_resources",
        return_value=[sample_resource, inactive],
    ):
        response = client.get("/resources")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_resources(sample_resource):
    with patch(
        "app.main.search_resources",
        return_value=[sample_resource],
    ) as mock_search:
        response = client.get(
            "/resources/search",
            params={"q": "housing", "limit": 3},
        )

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Michigan 211"
    mock_search.assert_called_once_with("housing", limit=3)


def test_search_no_matches():
    with patch(
        "app.main.search_resources",
        return_value=[],
    ):
        response = client.get(
            "/resources/search",
            params={"q": "astronomy"},
        )

    assert response.status_code == 200
    assert response.json() == []


def test_empty_search():
    response = client.get(
        "/resources/search",
        params={"q": "   "},
    )

    assert response.status_code == 422


def test_invalid_search_limit():
    response = client.get(
        "/resources/search",
        params={"q": "housing", "limit": 100},
    )

    assert response.status_code == 422


def test_valid_ai_request():
    result = {
        "answer": "Michigan 211 provides housing referrals.",
        "sources": [
            {
                "id": 1,
                "name": "Michigan 211",
                "url": "https://mi211.org/",
                "verified_at": "2026-12-29",
            }
        ],
        "resource_count": 1,
        "status": "generated",
        "disclaimer": "Resource navigation, not medical advice.",
    }

    with patch(
        "app.main.answer_question",
        return_value=result,
    ) as mock_answer:
        response = client.post(
            "/ask",
            json={
                "question": "Where can I find housing assistance?",
                "limit": 3,
            },
        )

    assert response.status_code == 200
    assert response.json()["status"] == "generated"
    assert response.json()["resource_count"] == 1
    assert response.json()["sources"][0]["name"] == "Michigan 211"

    mock_answer.assert_called_once_with(
        "Where can I find housing assistance?",
        limit=3,
    )


def test_ai_no_matches():
    result = {
        "answer": "No matching resources found.",
        "sources": [],
        "resource_count": 0,
        "status": "no_match",
        "disclaimer": "Resource navigation, not medical advice.",
    }

    with patch(
        "app.main.answer_question",
        return_value=result,
    ):
        response = client.post(
            "/ask",
            json={"question": "astronomy"},
        )

    assert response.status_code == 200
    assert response.json()["status"] == "no_match"
    assert response.json()["sources"] == []


@pytest.mark.parametrize(
    "payload",
    [
        {"question": ""},
        {"question": "   "},
        {"question": "a" * 2001},
        {"question": 123},
        {"question": "housing", "limit": 0},
        {"question": "housing", "limit": 6},
        {"question": "housing", "limit": "3"},
        {"question": "housing", "unexpected": True},
        {},
    ],
)
def test_invalid_ai_request(payload):
    with patch("app.main.answer_question") as mock_answer:
        response = client.post("/ask", json=payload)

    assert response.status_code == 422
    mock_answer.assert_not_called()


def test_ai_service_unavailable():
    with patch(
        "app.main.answer_question",
        side_effect=RuntimeError("Internal API failure"),
    ):
        response = client.post(
            "/ask",
            json={"question": "housing"},
        )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "AI service temporarily unavailable."
    )


def test_database_unavailable():
    with patch(
        "app.main.get_all_resources",
        side_effect=sqlite3.OperationalError("Database failure"),
    ):
        response = client.get("/resources")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Resource database unavailable."
    )


def test_search_database_unavailable():
    with patch(
        "app.main.search_resources",
        side_effect=sqlite3.OperationalError("Database failure"),
    ):
        response = client.get(
            "/resources/search",
            params={"q": "housing"},
        )

    assert response.status_code == 503


def test_ask_database_unavailable():
    with patch(
        "app.main.answer_question",
        side_effect=sqlite3.OperationalError("Database failure"),
    ):
        response = client.post(
            "/ask",
            json={"question": "housing"},
        )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Resource database unavailable."
    )