
# Day 4 — Retrieval-Augmented Generation

Date: December 30, 2026

## Objective

Integrate the Claude API with the NorthStar AI
resource repository to support source-grounded
healthcare and community resource navigation.

## Implementation

- Extended the Claude client with optional context.
- Preserved backward compatibility.
- Implemented independent context validation.
- Created a dedicated RAG service layer.
- Connected SQLite retrieval to Claude generation.
- Serialized retrieved resource records into JSON.
- Implemented deterministic no-match responses.
- Attached source metadata directly from SQLite.
- Included resource verification dates.
- Added medical and crisis-support disclaimers.
- Preserved existing API exception handling.

## Architecture

User Question
    -> Resource Retrieval
    -> Context Construction
    -> Claude API
    -> Structured Response
    -> Source Metadata and Safety Notice

## Automated Testing

Total tests: 36
Passed: 36
Failed: 0
Execution time: 2.24 seconds

Test distribution:

- Claude API integration: 9
- Database and retrieval: 12
- RAG and context integration: 15

## Live Integration Results

A housing assistance query successfully retrieved
Michigan 211 and generated a contextual response
with official source information.

An unrelated astronomy query returned a deterministic
no-match response without requiring an API call.

## Engineering Decisions

Keyword retrieval was retained to minimize
infrastructure complexity.

The default retrieval limit is three resources.

User questions are limited to 2,000 characters.
Resource context is limited to 20,000 characters.

Source metadata is attached programmatically rather
than relying on the language model to generate it.

## Responsible AI Considerations

- Resource recommendations use retrieved context.
- Missing information is acknowledged.
- Official source metadata supports traceability.
- No-match behavior reduces unsupported generation.
- Users are encouraged to verify resource information.

## Known Limitations

- RAG does not eliminate hallucinations.
- Retrieved sources do not validate every model claim.
- Keyword retrieval may miss relevant resources.
- The dataset currently contains five resources.
- Prompt injection resistance requires evaluation.
- Sensitive information filtering is not implemented.
- Crisis detection requires dedicated safeguards.
- Automated tests primarily use mocked API responses.
- Production readiness has not been established.

## Next Milestone

Day 5 — FastAPI Backend

Expose the RAG service through structured API
endpoints with request validation, response models,
error handling, and automated endpoint testing.
