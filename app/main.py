
"""FastAPI backend for NorthStar AI."""

import sqlite3
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query

from app.rag_service import answer_question
from app.resource_repository import (
    get_all_resources,
    search_resources,
)
from app.schemas import (
    AskRequest,
    AskResponse,
    HealthResponse,
    ResourceResponse,
)


APP_VERSION = "0.1.0"

app = FastAPI(
    title="NorthStar AI",
    description=(
        "An experimental AI-powered healthcare "
        "and community resource navigation service."
    ),
    version=APP_VERSION,
)


@app.get("/")
def root():
    """Return basic application information."""

    return {
        "name": "NorthStar AI",
        "version": APP_VERSION,
        "description": "Community resource navigation",
        "documentation": "/docs",
    }


@app.get("/health", response_model=HealthResponse)
def health():
    """Check whether the application is running."""

    return {
        "status": "ok",
        "service": "northstar-ai",
        "version": APP_VERSION,
    }


@app.get(
    "/resources",
    response_model=list[ResourceResponse],
)
def list_resources():
    """Return active community resources."""

    try:
        resources = get_all_resources()

        return [
            resource
            for resource in resources
            if resource["is_active"]
        ]

    except sqlite3.Error:
        raise HTTPException(
            status_code=503,
            detail="Resource database unavailable.",
        ) from None


@app.get(
    "/resources/search",
    response_model=list[ResourceResponse],
)
def find_resources(
    q: Annotated[
        str,
        Query(min_length=1, max_length=2000),
    ],
    limit: Annotated[
        int,
        Query(ge=1, le=5),
    ] = 3,
):
    """Search available community resources."""

    if not q.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be empty.",
        )

    try:
        return search_resources(
            q.strip(),
            limit=limit,
        )

    except sqlite3.Error:
        raise HTTPException(
            status_code=503,
            detail="Resource database unavailable.",
        ) from None


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    """Generate a source-grounded AI response."""

    try:
        return answer_question(
            request.question,
            limit=request.limit,
        )

    except sqlite3.Error:
        raise HTTPException(
            status_code=503,
            detail="Resource database unavailable.",
        ) from None

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service temporarily unavailable.",
        ) from None
