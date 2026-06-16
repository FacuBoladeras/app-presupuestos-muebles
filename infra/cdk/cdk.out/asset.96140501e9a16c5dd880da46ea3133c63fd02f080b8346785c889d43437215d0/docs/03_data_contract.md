# Data Contract

## Request Model

The Lambda request body will represent a full quote submission.

## Top-Level Fields

- `client`
- `quote`
- `business`
- `project_summary`
- `technical_description`
- `sections`
- `additional_items`
- `payment_terms`
- `commercial_terms`
- `delivery_conditions`
- `installation_conditions`

## Proposed Entity Model

### Client

- `name: str` required
- `phone: str | None`
- `email: str | None`
- `address: str | None`

### QuoteInfo

- `date: date` required
- `valid_until: date` required
- `currency_default: Literal["ARS", "USD"]` required
- `notes: str | None`

### Business

- `name: str` required
- `slogan: str | None`
- `city: str | None`
- `logo_key: str | None`

### QuoteItem

- `code: str | None`
- `quantity: int` required, minimum 1
- `description: str` required
- `unit_price: Decimal | None`
- `currency: Literal["ARS", "USD"] | None`
- `notes: str | None`

### QuoteSection

- `title: str` required
- `description: str | None`
- `items: list[QuoteItem]` required
- `subtotal_label: str | None`
- `subtotal_amount: Decimal | None`
- `currency: Literal["ARS", "USD"] | None`

### AdditionalItem

- `description: str` required
- `amount: Decimal` required, minimum 0
- `currency: Literal["ARS", "USD"]` required

### FullQuoteRequest

- Aggregates all previous entities.
- Requires at least one section.
- Allows long descriptive text blocks.

## Derived Business Rules

- Empty strings may be normalized to `None` for optional fields.
- For Slice 1, a section subtotal is authoritative when explicitly provided; otherwise the section total is computed from priced items.
- Mixed-currency sections are allowed only if each priced item declares its currency clearly.
- Grand totals across currencies are forbidden unless exchange-rate support is added later.

## Response Model

### Success

```json
{
  "quote_id": "Q-2026-000001",
  "status": "generated",
  "pdf_key": "quotes/2026/05/Q-2026-000001.pdf",
  "download_url": "https://example-presigned-url",
  "totals": {
    "ARS": "$ 5.000.000",
    "USD": "U$S 2.430"
  }
}
```

### Validation Error

```json
{
  "error": "validation_error",
  "message": "Invalid quote payload",
  "details": []
}
```

### Processing Error

```json
{
  "error": "pdf_generation_error",
  "message": "Could not generate PDF"
}
```

## Open Contract Decisions

- Whether `project_summary` will remain a single text field or a structured object.
- Whether item-level `unit_price` is always required or only for certain section types.
