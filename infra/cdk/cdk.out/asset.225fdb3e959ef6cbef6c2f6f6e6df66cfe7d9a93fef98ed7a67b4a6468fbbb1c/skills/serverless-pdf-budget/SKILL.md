# skills/serverless-pdf-budget/SKILL.md

## Skill: Serverless PDF Budget Generator

Use this skill when implementing the business logic, data model, Streamlit UI, Lambda handler, and PDF generation flow for the melamine furniture budget application.

---

## Purpose

Build a simple, reliable system that converts structured furniture quote data into a professional PDF budget.

The system must support:

* Client data capture
* Furniture sections
* Item tables
* Subtotals
* Additional items
* Payment terms
* Commercial terms
* PDF generation
* Private storage in S3
* Metadata persistence

---

## Primary workflow

Always implement in this order:

1. Define or update the input schema.
2. Add or update sample payloads.
3. Validate payload with Pydantic.
4. Implement pure calculation logic.
5. Implement PDF rendering locally.
6. Add unit tests.
7. Wrap logic in Lambda handler.
8. Add S3 persistence.
9. Add API Gateway integration.
10. Connect Streamlit last.

Do not start with AWS infrastructure before the local PDF generation works.

---

## Core files

Expected files:

```text
services/quote_pdf_lambda/models.py
services/quote_pdf_lambda/pricing.py
services/quote_pdf_lambda/pdf_renderer.py
services/quote_pdf_lambda/handler.py
services/quote_pdf_lambda/sample_payloads/basic_quote.json
app/streamlit_app/main.py
tests/unit/test_models.py
tests/unit/test_pricing.py
tests/unit/test_pdf_renderer.py
tests/contract/test_lambda_contract.py
```

---

## Data modeling rules

Use Pydantic models for:

* Client
* Business
* QuoteInfo
* QuoteItem
* QuoteSection
* AdditionalItem
* PaymentTerms
* CommercialTerms
* FullQuoteRequest
* QuoteResponse

Validation rules:

* Client name is required.
* Quote date is required.
* At least one section is required.
* Every section must have a title.
* Every item must have quantity >= 1.
* Currency must be one of: ARS, USD.
* Amounts must be non-negative.
* Long descriptions must be allowed.
* Optional fields must be explicitly optional.

---

## Pricing rules

Implement pricing as pure functions.

Required functions:

```python
format_currency(amount: Decimal | int | float, currency: str) -> str
calculate_section_total(section: QuoteSection) -> MoneyTotal
calculate_additional_total(items: list[AdditionalItem]) -> dict[str, Decimal]
calculate_totals_by_currency(request: FullQuoteRequest) -> dict[str, Decimal]
```

Rules:

* Never mix ARS and USD into one grand total unless an exchange rate is explicitly provided.
* Preserve subtotals per currency.
* Use Argentine-style formatting for ARS.
* Use `U$S` for USD.
* Avoid floating point for money where possible; prefer Decimal.

---

## PDF rendering rules

Prefer ReportLab for MVP.

The renderer must expose:

```python
def render_quote_pdf(request: FullQuoteRequest) -> bytes:
    ...
```

PDF requirements:

* A4 page size
* Consistent margins
* Header on every page
* Footer with page number
* Quote number and date
* Client block
* Technical description
* Section tables
* Additional items table
* Payment terms
* Important conditions
* Total summary
* Optional signature block

Design principles:

* Clean hierarchy
* Professional layout
* No overcrowded tables
* Wrapped text
* Clear section spacing
* Consistent fonts
* Tables must not visually collide
* Long rows should split safely or move to next page

Avoid:

* Pixel-perfect recreation of the sample PDF
* Tiny fonts
* Excessive borders
* Hard-coded page breaks
* Hard-coded client names
* Hard-coded prices
* Hard-coded logos unless loaded from config

---

## Streamlit UI rules

Streamlit should remain simple.

Required UI sections:

1. Datos del cliente
2. Datos del presupuesto
3. Descripcion tecnica
4. Sectores del amoblamiento
5. Adicionales
6. Formas de pago
7. Condiciones importantes
8. Vista previa
9. Generar PDF

Streamlit must:

* Validate required fields before submission.
* Show a structured preview before sending.
* Display backend errors clearly.
* Never expose AWS credentials.
* Use environment variables or Streamlit secrets for API endpoint and API token.
* Never generate production PDFs with incomplete required data.

---

## Lambda handler rules

The Lambda handler must:

1. Parse API Gateway event.
2. Validate JSON payload.
3. Reject invalid payloads with HTTP 400.
4. Generate PDF bytes.
5. Store PDF in S3.
6. Store quote metadata in DynamoDB.
7. Return HTTP 200 with quote_id and presigned_url.
8. Log only minimal non-sensitive metadata.

Expected response:

```json
{
  "quote_id": "Q-2026-000001",
  "status": "generated",
  "pdf_key": "quotes/2026/05/Q-2026-000001.pdf",
  "download_url": "https://...",
  "totals": {
    "ARS": "$ 5.000.000",
    "USD": "U$S 2.430"
  }
}
```

---

## Error behavior

Return stable errors:

```json
{
  "error": "validation_error",
  "message": "Invalid quote payload",
  "details": []
}
```

```json
{
  "error": "pdf_generation_error",
  "message": "Could not generate PDF"
}
```

```json
{
  "error": "storage_error",
  "message": "Could not store PDF"
}
```

Never return stack traces to the client.

---

## Testing checklist

Before marking this skill complete:

```bash
pytest tests/unit
pytest tests/contract
python scripts/render_sample_pdf.py
```

Verify:

* Sample PDF opens correctly.
* Long descriptions wrap.
* Multiple sections render.
* ARS and USD totals are separate.
* Invalid payload returns 400.
* Lambda response shape is stable.

---

## Completion criteria

This skill is complete when:

* Local sample PDF generation works.
* Lambda contract tests pass.
* Streamlit can submit sample data.
* Generated PDF is stored in S3.
* User receives a presigned URL.
* Memory files are updated with implementation decisions.
