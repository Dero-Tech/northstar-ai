
"""Automated RAG and context tests for NorthStar AI."""

import json
from unittest.mock import patch, MagicMock

import pytest

from app.claude_client import ask_claude
from app.rag_service import (
    answer_question,
    build_context,
    NO_MATCH_RESPONSE,
    SAFETY_NOTICE,
)
from app.resource_repository import get_all_resources
from scripts.seed_database import seed_database


@pytest.fixture
def seeded_db(tmp_path):
    db_path = tmp_path / "test.db"
    seed_database(db_path=db_path)
    return db_path


def test_context_contains_resource(seeded_db):
    resources = get_all_resources(seeded_db)
    context = build_context(resources)

    assert "Michigan 211" in context


def test_context_is_valid_json(seeded_db):
    resources = get_all_resources(seeded_db)
    context = json.loads(build_context(resources))

    assert len(context) == 5
    assert "source_url" in context[0]


def test_grounded_answer(seeded_db):
    with patch(
        "app.rag_service.ask_claude"
    ) as mock_claude:

        mock_claude.return_value = "Contact Michigan 211."

        result = answer_question(
            "housing", db_path=seeded_db
        )

        assert result["status"] == "generated"
        assert result["answer"] == "Contact Michigan 211."
        assert result["resource_count"] == 1

        mock_claude.assert_called_once()


def test_context_passed_to_claude(seeded_db):
    with patch(
        "app.rag_service.ask_claude"
    ) as mock_claude:

        mock_claude.return_value = "Test answer"

        answer_question("housing", db_path=seeded_db)

        args, kwargs = mock_claude.call_args

        assert args[0] == "housing"
        assert "Michigan 211" in kwargs["context"]


def test_source_attribution(seeded_db):
    with patch(
        "app.rag_service.ask_claude",
        return_value="Test answer",
    ):
        result = answer_question(
            "housing", db_path=seeded_db
        )

    assert result["sources"][0]["name"] == "Michigan 211"
    assert result["sources"][0]["url"] == "https://mi211.org/"
    assert result["sources"][0]["verified_at"]


def test_no_match_skips_api(seeded_db):
    with patch(
        "app.rag_service.ask_claude"
    ) as mock_claude:

        result = answer_question(
            "astronomy", db_path=seeded_db
        )

        assert result["status"] == "no_match"
        assert result["answer"] == NO_MATCH_RESPONSE
        assert result["sources"] == []
        assert result["resource_count"] == 0

        mock_claude.assert_not_called()


def test_safety_notice(seeded_db):
    result = answer_question(
        "astronomy", db_path=seeded_db
    )

    assert result["disclaimer"] == SAFETY_NOTICE
    assert "911" in result["disclaimer"]
    assert "988" in result["disclaimer"]


def test_empty_question(seeded_db):
    with pytest.raises(ValueError):
        answer_question("", db_path=seeded_db)


def test_invalid_question_type(seeded_db):
    with pytest.raises(TypeError):
        answer_question(123, db_path=seeded_db)


def test_oversized_question(seeded_db):
    with pytest.raises(ValueError):
        answer_question("a" * 2001, db_path=seeded_db)


def test_api_failure_propagates(seeded_db):
    with patch(
        "app.rag_service.ask_claude",
        side_effect=RuntimeError("Service unavailable"),
    ):
        with pytest.raises(RuntimeError):
            answer_question("housing", db_path=seeded_db)


def test_invalid_context_type():
    with pytest.raises(TypeError):
        ask_claude("housing", context=123)


def test_empty_context():
    with pytest.raises(ValueError):
        ask_claude("housing", context="   ")


def test_oversized_context():
    with pytest.raises(ValueError):
        ask_claude("housing", context="a" * 20001)


def test_claude_context_integration():
    with patch("app.claude_client.Anthropic") as mock_api:

        block = MagicMock()
        block.type = "text"
        block.text = "Contact Michigan 211."

        client = mock_api.return_value
        client.messages.create.return_value.content = [block]

        result = ask_claude(
            "housing",
            context="Michigan 211 provides housing referrals.",
        )

        kwargs = client.messages.create.call_args.kwargs

        assert result == "Contact Michigan 211."
        assert "Michigan 211" in kwargs["messages"][0]["content"]
        assert "housing" in kwargs["messages"][0]["content"]
        assert "Use only the supplied" in kwargs["system"]
