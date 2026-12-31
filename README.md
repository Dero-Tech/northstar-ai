
# NorthStar AI
## Community Healthcare Resource Navigator

### Project Overview

NorthStar AI is an AI-powered community resource
navigation platform designed to help individuals
discover healthcare, mental health, veteran services,
and community assistance resources.

The project combines artificial intelligence,
software engineering, cybersecurity, and public
service to address barriers to accessing community
healthcare resources.

### Mission

Improve access to community resources through
responsible, accessible, and trustworthy AI.

### Planned Features

- Claude-powered resource navigation
- Healthcare and community resource directory
- Veteran support resource discovery
- Natural language user interface
- Source-grounded AI responses
- Privacy and security safeguards
- Automated testing and LLM evaluations
- User feedback and iterative improvements

### Technology Stack

- Python
- Anthropic Claude API
- FastAPI
- Streamlit
- SQLite
- Pytest
- Git and GitHub

### Responsible AI Framework

This project incorporates the four competencies
from Anthropic's AI Fluency framework:

- Delegation
- Description
- Discernment
- Diligence

The application will not provide medical diagnoses
or collect protected health information.

### Developer

David Derouselle

Public service and healthcare professional
transitioning into AI and software engineering.

GitHub: https://github.com/Dero-Tech

## Development Status

Last updated: December 9, 2026

- [x] Development environment configured
- [x] Project dependencies installed
- [x] Security exclusions configured
- [x] Git repository initialized
- [x] Claude API integration
- [x] Input validation
- [x] API exception handling
- [x] Automated unit testing
- [ ] Resource database
- [ ] Backend development
- [ ] Frontend development
- [ ] AI safety evaluations
- [ ] Deployment
- [ ] User testing and feedback

### Automated Testing

| Metric | Result |
|---|---|
| Tests passed | 9/9 |
| Pass rate | 100% |
| Failed tests | 0 |

### Development Logs

- [Day 2 — Claude API Integration](docs/day-02-claude-integration.md)

Project currently under active development.

## Day 3 — Database and Resource Retrieval

Status: Implemented and tested

NorthStar AI now includes a SQLite-backed healthcare
resource repository with automated JSON ingestion,
data validation, duplicate prevention, and keyword
retrieval with relevance scoring.

### Current Development Metrics

| Metric | Result |
|---|---|
| Automated tests | 21 passing |
| Claude API tests | 9 |
| Database tests | 12 |
| Initial resource records | 5 |
| Latest test execution | 2.85 seconds |

### Reproduce the Database

```bash
python -m app.database
python -m scripts.seed_database
python -m pytest -q
```

### Responsible AI Foundation

Resource records include official source URLs,
eligibility information, and verification dates.

The application is intended for resource navigation,
not medical diagnosis or treatment recommendations.

Source-grounded Claude integration and comprehensive
AI safety evaluations are planned for future milestones.

[Day 3 Engineering Documentation](docs/day-03-database.md)

## Day 4 — Retrieval-Augmented Generation

Status: Implemented and tested

NorthStar AI now integrates its SQLite resource
repository with the Anthropic Claude API through
a dedicated RAG service.

### Implemented Capabilities

- Keyword-based resource retrieval
- Structured context augmentation
- Context-aware Claude responses
- Database-backed source attribution
- Deterministic no-match fallback
- Input and context validation
- Responsible AI safety notices

### Development Metrics

| Metric | Result |
|---|---|
| Automated tests | 36 passing |
| Claude API tests | 9 |
| Database tests | 12 |
| RAG and context tests | 15 |
| Resource records | 5 |
| Live RAG integration | Successful |
| No-match fallback | Successful |

### Run a RAG Demonstration

```bash
python -c "from app.rag_service import answer_question; print(answer_question('housing assistance'))"
```

A configured Anthropic API key and initialized
resource database are required for matched queries.

NorthStar AI remains an experimental resource
navigation application, not a medical advice system.

[Day 4 Engineering Documentation](docs/day-04-rag.md)
## Day 5 — FastAPI REST API

Status: Implemented and tested

### Completed Features

- REST API for resource navigation
- Pydantic request and response validation
- Resource listing and search endpoints
- Source-grounded AI question endpoint
- Application health endpoint
- Swagger API documentation
- Database and AI service error handling
- 23 new automated API tests

### Current Testing Status

59 automated tests passing.

### Run the Backend

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation:
http://127.0.0.1:8000/docs

### Next Steps

- Streamlit frontend
- Responsible AI evaluations
- Deployment and user feedback

[Day 5 Engineering Documentation](docs/day-05-fastapi.md)