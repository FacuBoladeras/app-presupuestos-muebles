# Architecture

## Chosen MVP Architecture

```text
Streamlit UI
  -> API Gateway HTTP API
  -> Lambda: generate_quote_pdf
  -> S3 private bucket
  -> DynamoDB quote metadata table
  -> CloudWatch Logs
```

## Why This Architecture

- It minimizes operational complexity for the MVP.
- It keeps the request/response flow easy to reason about.
- It avoids introducing queues, workers, or orchestration before local PDF generation is proven.

## Component Responsibilities

### Streamlit App

- Captures operator input.
- Validates obvious required fields before submission.
- Shows a structured preview.
- Calls the HTTP API.

### API Gateway HTTP API

- Exposes `POST /quotes`.
- Forwards requests to Lambda.
- Defines the public integration boundary.

### Lambda `generate_quote_pdf`

- Parses the API event.
- Validates payload with Pydantic.
- Calculates totals.
- Renders the PDF.
- Stores the PDF in S3.
- Stores metadata in DynamoDB.
- Returns a stable response.

### S3 Bucket

- Stores generated PDFs only.
- Remains private.
- Uses presigned URLs for temporary access.

### DynamoDB Table

- Stores quote metadata only.
- Uses `quote_id` as the primary key.
- Avoids storing PDF bytes or excessive personal data.

### CloudWatch Logs

- Stores operational logs with explicit retention.
- Logs request_id, quote_id, status, duration, and error category.

## Logical Module Split

```text
services/quote_pdf_lambda/
  models.py
  pricing.py
  pdf_renderer.py
  storage.py
  handler.py
  sample_payloads/
app/streamlit_app/
  main.py
tests/
  unit/
  contract/
  infrastructure/
```

## Architectural Constraints

- Local PDF generation must work before AWS persistence is added.
- Pricing logic must remain pure and testable.
- PDF renderer must not depend on API Gateway or boto3 internals.
- Infrastructure must stay inside the allowed AWS scope defined in `AGENTS.md`.

## Planned Vertical Slices

1. Local payload validation, totals, and PDF generation.
2. Lambda handler and stable API contract.
3. S3 persistence and presigned URL generation.
4. API Gateway integration.
5. DynamoDB metadata storage.
6. Streamlit operator workflow.
7. Security hardening and deployment readiness.

## Current Local Verification Path

```text
Streamlit local app
  -> local quote service
  -> Pydantic validation
  -> pricing module
  -> ReportLab PDF renderer
  -> local filesystem output
```

This local flow is intentionally used before Lambda integration so the team can verify payload shape, PDF layout, and UX direction without AWS variables in the loop.

## Deferred Alternative

An asynchronous architecture using SQS and a worker Lambda is explicitly deferred until synchronous generation proves too slow or unreliable.
