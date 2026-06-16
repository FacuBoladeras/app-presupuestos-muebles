# Requirements

## Functional Requirements

### FR-01 Quote Capture

The system must allow an operator to enter quote data including client details, quote dates, business information, technical description, furniture sections, items, additional items, payment terms, and commercial conditions.

### FR-02 Structured Validation

The backend must validate the incoming payload with Pydantic before any calculation, rendering, or persistence occurs.

### FR-03 Section-Based Budget Modeling

The quote model must support multiple named sections, each with zero or more descriptive fields and one or more items.

### FR-04 Currency-Aware Totals

The system must calculate subtotals and totals by currency without mixing ARS and USD unless an explicit exchange-rate feature is introduced later.

### FR-05 PDF Generation

The backend must generate a professional PDF that includes header, client block, project summary, technical description, section tables, subtotals, additional items, total summary, payment terms, important conditions, and signature block.

### FR-06 Private Storage

The generated PDF must be stored in a private S3 bucket with server-side encryption and blocked public access.

### FR-07 Metadata Persistence

The system must store quote metadata in DynamoDB, including quote_id, created_at, status, pdf_key, client display name, and totals by currency.

### FR-08 Temporary Access

The response must include a presigned download URL for temporary PDF access.

### FR-09 Stable API Response

The backend must return a stable JSON response containing quote_id, status, pdf_key, download_url, and totals.

### FR-10 Stable Error Response

The backend must return predictable error payloads for validation, PDF generation, and storage failures without exposing stack traces.

## Non-Functional Requirements

### NFR-01 Security

- No public buckets.
- No wildcard admin IAM policies.
- No credentials in source code.
- No full payload logging in production mode.

### NFR-02 Reproducibility

- Infrastructure must be defined as code.
- Deployment must require plan/diff review and human approval.

### NFR-03 Determinism

- PDF generation must be deterministic for fixed input during tests.

### NFR-04 Maintainability

- Core pricing and formatting logic must be implemented as pure functions.
- PDF rendering must be isolated from AWS integration concerns.

### NFR-05 Testability

- The system must include unit, contract, PDF, and infrastructure safety tests.

## Acceptance Scenarios

### Scenario 1: Valid Quote Submission

- Given a valid quote payload
- When the operator submits it
- Then the backend validates the payload, generates a PDF, stores it privately, persists metadata, and returns a presigned URL

### Scenario 2: Invalid Payload

- Given a payload missing required fields or containing invalid values
- When the backend receives it
- Then the API responds with HTTP 400 and a stable validation error body

### Scenario 3: Multi-Currency Quote

- Given a quote containing ARS and USD sections
- When totals are calculated
- Then the system returns separate totals by currency and does not compute a combined grand total

### Scenario 4: Long Descriptions

- Given section items with long descriptions
- When the PDF is rendered
- Then the text wraps cleanly and the PDF is generated without layout exceptions

### Scenario 5: Secure Storage

- Given a successfully generated PDF
- When it is stored
- Then the object is private, the bucket remains non-public, and access is granted only via a temporary presigned URL
