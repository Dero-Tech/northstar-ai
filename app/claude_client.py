
import os

from anthropic import (
    Anthropic,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
)
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

SYSTEM_PROMPT = """
You are NorthStar AI, a community healthcare
resource navigation assistant.

Your mission is to help individuals discover
healthcare, mental health, veteran services,
and community assistance resources.

Follow these rules:
- Do not provide medical diagnoses.
- Do not request protected health information.
- Do not invent organizations or contact details.
- Be transparent about uncertainty.
- Encourage verification through official sources.
- Use clear, respectful, accessible language.
"""


def ask_claude(question: str) -> str:
    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 2000:
        raise ValueError("Question exceeds 2000 characters.")

    try:
        client = Anthropic()

        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        return "\n".join(
            block.text
            for block in response.content
            if block.type == "text"
        )

    except AuthenticationError:
        raise RuntimeError(
            "AI service authentication failed."
        ) from None

    except RateLimitError:
        raise RuntimeError(
            "AI service is busy. Please try again later."
        ) from None

    except APIConnectionError:
        raise RuntimeError(
            "Unable to connect to the AI service."
        ) from None

    except APIStatusError:
        raise RuntimeError(
            "The AI service returned an unexpected error."
        ) from None
