
"""Retrieval-augmented generation for NorthStar AI."""

import json

from app.claude_client import ask_claude
from app.database import DB_PATH
from app.resource_repository import search_resources


NO_MATCH_RESPONSE = (
    "I could not find a matching resource in the "
    "NorthStar AI database. Please try rephrasing "
    "your question or consult an official service provider."
)

SAFETY_NOTICE = (
    "NorthStar AI provides resource navigation, not "
    "medical advice. Confirm information and eligibility "
    "with the official provider. If you are in immediate "
    "danger or experiencing a medical emergency in the "
    "United States, call 911. For suicide or emotional "
    "crisis support, call or text 988."
)


def build_context(resources):
    """Convert retrieved resources into structured context."""

    records = []

    for resource in resources:
        records.append({
            "id": resource["id"],
            "name": resource["name"],
            "organization": resource["organization"],
            "category": resource["category"],
            "description": resource["description"],
            "eligibility": resource["eligibility"],
            "location": resource["location"],
            "phone": resource.get("phone"),
            "website": resource["website"],
            "source_url": resource["source_url"],
            "verified_at": resource["verified_at"],
        })

    return json.dumps(records, ensure_ascii=False, indent=2)


def answer_question(question, limit=3, db_path=DB_PATH):
    """Retrieve resources and generate a contextual answer."""

    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 2000:
        raise ValueError("Question exceeds 2000 characters.")

    resources = search_resources(
        question,
        limit=limit,
        db_path=db_path,
    )

    if not resources:
        return {
            "answer": NO_MATCH_RESPONSE,
            "sources": [],
            "resource_count": 0,
            "status": "no_match",
            "disclaimer": SAFETY_NOTICE,
        }

    context = build_context(resources)

    answer = ask_claude(question, context=context)

    sources = [
        {
            "id": resource["id"],
            "name": resource["name"],
            "url": resource["source_url"],
            "verified_at": resource["verified_at"],
        }
        for resource in resources
    ]

    return {
        "answer": answer,
        "sources": sources,
        "resource_count": len(resources),
        "status": "generated",
        "disclaimer": SAFETY_NOTICE,
    }
