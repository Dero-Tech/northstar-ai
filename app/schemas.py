
"""Request and response schemas for NorthStar AI."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AskRequest(BaseModel):
    """Validate incoming questions."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Question about community resources.",
    )

    limit: int = Field(
        default=3,
        ge=1,
        le=5,
        strict=True,
    )


class SourceResponse(BaseModel):
    """Source attribution for a retrieved resource."""

    id: int
    name: str
    url: str
    verified_at: str


class AskResponse(BaseModel):
    """Structured response from the RAG service."""

    answer: str
    sources: list[SourceResponse]
    resource_count: int = Field(ge=0)
    status: Literal["generated", "no_match"]
    disclaimer: str


class ResourceResponse(BaseModel):
    """Public resource information."""

    id: int
    name: str
    organization: str
    category: str
    description: str
    eligibility: str
    location: str
    phone: str | None = None
    website: str
    source_url: str
    verified_at: str
    is_active: bool


class HealthResponse(BaseModel):
    """Application liveness response."""

    status: Literal["ok"]
    service: str
    version: str
