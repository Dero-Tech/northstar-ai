# Day 5 — FastAPI Backend

Date: December 30, 2026
Status: Implemented and tested

## Objective

Expose NorthStar AI's resource retrieval and
AI generation capabilities through a structured REST API.

## Implementation

- FastAPI application and REST endpoints
- Pydantic request and response schemas
- Input validation and resource limits
- Structured JSON responses
- Database and AI service error handling
- Interactive Swagger API documentation
- Active resource filtering

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application liveness |
| GET | /resources | List active resources |
| GET | /resources/search | Search resources |
| POST | /ask | Generate grounded AI responses |
| GET | /docs | Interactive API documentation |

## Security and Reliability

- Questions limited to 2000 characters
- Retrieval limits restricted to 1–5 resources
- Unexpected request fields rejected
- Invalid requests return HTTP 422
- Dependency failures return HTTP 503
- Internal exception details are not exposed
- API credentials remain outside version control

## Testing Results

- Claude integration: 9 tests passed
- Database and retrieval: 12 tests passed
- RAG service: 15 tests passed
- REST API: 23 tests passed
- Total: 59 tests passed
- Failed tests: 0
- Execution time: 3.25 seconds

## Live Integration Testing

Successfully verified:

- GET /health returned HTTP 200
- POST /ask returned HTTP 200
- Housing assistance query retrieved Michigan 211
- Claude generated a resource-grounded response
- Source metadata and safety disclaimer were returned

## Architecture

User → FastAPI → RAG Service → SQLite → Claude API
→ Structured JSON Response

## Future Improvements

- Graceful degradation when the LLM is unavailable
- Authentication and rate limiting
- Dependency readiness checks
- Structured logging and monitoring
- Expanded responsible AI evaluations
- Production deployment and security testing

## Engineering Reflection

The application can potentially remain useful during
an AI service outage by returning retrieved database
records directly through a fallback mechanism.

This approach is known as graceful degradation.
It is proposed but not yet implemented.

## Next Milestone

Day 6 — Streamlit graphical user interface.