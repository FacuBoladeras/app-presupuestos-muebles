# Data Contract

## Request Model

The Lambda request body represents one furniture quote with descriptive components and one explicit final commercial price.

## Top-Level Fields

- `client`
- `quote`
- `business`
- `furniture_name`
- `furniture_description`
- `dimensions`
- `project_summary`
- `technical_description`
- `components`
- `final_price`
- `additional_items`
- `payment_terms`
- `commercial_terms`
- `delivery_conditions`
- `installation_conditions`

## Entity Model

### QuoteComponent

- `code: str | None`
- `quantity: int` required, minimum 1
- `description: str` required
- `notes: str | None`

### FinalPrice

- `amount: Decimal` required, minimum 0
- `currency: Literal["ARS", "USD"]` required

### FullQuoteRequest

- Requires at least one component.
- Requires explicit final price.
- Additional items remain optional and can use ARS or USD.

## Business Rules

- Components are descriptive (no unit price per component in this flow).
- `final_price` is the authoritative commercial amount for the main furniture.
- Totals are grouped by currency.
- No cross-currency grand total unless exchange-rate support is added in future slices.

## Response Model

### Success

```json
{
  "quote_id": "Q-2026-000001",
  "status": "generated",
  "pdf_key": "quotes/2026/05/Q-2026-000001.pdf",
  "download_url": "https://example-presigned-url",
  "totals": {
    "ARS": "$ 381.200"
  }
}
```
