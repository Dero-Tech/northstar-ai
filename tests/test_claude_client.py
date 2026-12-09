from unittest.mock import patch, MagicMock

import httpx
import pytest

from anthropic import (
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
)

from app.claude_client import ask_claude


def test_empty_question():
    with pytest.raises(ValueError, match="Question cannot be empty"):
        ask_claude("")


def test_whitespace_question():
    with pytest.raises(ValueError, match="Question cannot be empty"):
        ask_claude("   ")


def test_question_too_long():
    with pytest.raises(ValueError, match="Question exceeds 2000 characters"):
        ask_claude("A" * 2001)


def test_invalid_question_type():
    with pytest.raises(TypeError, match="Question must be a string"):
        ask_claude(123)
@patch("app.claude_client.Anthropic")
def test_successful_claude_response(mock_anthropic):
    mock_client = mock_anthropic.return_value

    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(
            type="text",
            text="Welcome to NorthStar AI."
        )
    ]

    mock_client.messages.create.return_value = mock_response

    result = ask_claude("Hello")

    assert result == "Welcome to NorthStar AI."
    mock_client.messages.create.assert_called_once()
@patch("app.claude_client.Anthropic")
def test_api_connection_error(mock_anthropic):
    mock_client = mock_anthropic.return_value

    mock_client.messages.create.side_effect = APIConnectionError(
        request=httpx.Request(
            "POST",
            "https://api.anthropic.com/v1/messages"
        )
    )

    with pytest.raises(
        RuntimeError,
        match="Unable to connect to the AI service"
    ):
        ask_claude("Hello")
@patch("app.claude_client.Anthropic")
def test_authentication_error(mock_anthropic):
    mock_client = mock_anthropic.return_value

    response = httpx.Response(
        status_code=401,
        request=httpx.Request(
            "POST",
            "https://api.anthropic.com/v1/messages"
        )
    )

    mock_client.messages.create.side_effect = AuthenticationError(
        message="Invalid API key",
        response=response,
        body=None
    )

    with pytest.raises(
        RuntimeError,
        match="AI service authentication failed"
    ):
        ask_claude("Hello")
@patch("app.claude_client.Anthropic")
def test_rate_limit_error(mock_anthropic):
    mock_client = mock_anthropic.return_value

    response = httpx.Response(
        status_code=429,
        request=httpx.Request(
            "POST",
            "https://api.anthropic.com/v1/messages"
        )
    )

    mock_client.messages.create.side_effect = RateLimitError(
        message="Rate limit exceeded",
        response=response,
        body=None
    )

    with pytest.raises(
        RuntimeError,
        match="AI service is busy"
    ):
        ask_claude("Hello")
@patch("app.claude_client.Anthropic")
def test_api_status_error(mock_anthropic):
    mock_client = mock_anthropic.return_value

    response = httpx.Response(
        status_code=500,
        request=httpx.Request(
            "POST",
            "https://api.anthropic.com/v1/messages"
        )
    )

    mock_client.messages.create.side_effect = APIStatusError(
        message="Internal server error",
        response=response,
        body=None
    )

    with pytest.raises(
        RuntimeError,
        match="The AI service returned an unexpected error"
    ):
        ask_claude("Hello")