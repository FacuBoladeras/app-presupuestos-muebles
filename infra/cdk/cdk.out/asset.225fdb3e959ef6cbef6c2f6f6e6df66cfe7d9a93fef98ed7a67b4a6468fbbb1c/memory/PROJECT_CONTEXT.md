# Project Context

## Stable Context

- Project name: Melamina Budget PDF App.
- Goal: generate professional furniture budget PDFs from structured input.
- Frontend: Streamlit operator UI.
- Backend: AWS API Gateway HTTP API plus Lambda.
- Storage: private S3 for PDFs and DynamoDB for quote metadata.
- Logging: CloudWatch Logs with explicit retention.

## Architectural Direction

- Start with synchronous request/response architecture.
- Defer queue-based async processing unless performance demands it.
- Keep pricing logic pure and PDF rendering isolated from AWS integration.
- Use `services/quote_pdf_lambda/` as the Slice 1 service package to stay aligned with the planned Lambda-oriented module split.
- The current local-first workflow is `app/streamlit_app/main.py` -> `services/quote_pdf_lambda/local_service.py` -> validation/pricing/renderer -> filesystem output.
- AWS wrapper modules now exist: `services/quote_pdf_lambda/handler.py` and `services/quote_pdf_lambda/storage.py`.
- A full CDK stack now exists under `infra/cdk/` (API Gateway, Lambda, private S3, DynamoDB, CloudWatch logs).
- Infrastructure is synthesized/diffed but not deployed yet.
- Local sample payload lives under `services/quote_pdf_lambda/sample_payloads/basic_quote.json` and uses anonymized data only.

## Stack Direction

- Language: Python.
- Validation: Pydantic.
- PDF engine: ReportLab.
- Testing: pytest.
- Infra as code: CDK (selected).

## Pricing Model Direction

- Quote totals are grouped by currency and no cross-currency grand total is calculated.
- `unit_price` may be omitted for descriptive rows.
- Section `subtotal_amount`, when present, is treated as the authoritative commercial subtotal.
- If a section subtotal is absent, the subtotal is calculated from priced items in that section.

## Business Assumptions

- Quotes are prepared by internal staff, not end customers.
- Documents must support section-based furniture budgets and mixed ARS/USD totals.
- The reference PDF is a layout and business-flow reference only.

## Known Constraints

- No public S3 buckets.
- No broad IAM permissions.
- No production deployments.
- Dev region is set to `us-east-1`.
- For Slice 1, explicit section subtotals are authoritative when present; otherwise totals are computed from priced items.
- `requirements.txt` pins `cachetools<6` to stay compatible with the existing `google-auth` dependency in the local environment while keeping Streamlit usable.
- Streamlit hosting preference: Hugging Face (no EC2 for UI).
