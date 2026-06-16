# Decisions

## 2026-06-11 - Start with synchronous architecture

- Context: the MVP needs the smallest reliable end-to-end path from quote capture to generated PDF.
- Decision: use Streamlit -> API Gateway HTTP API -> Lambda -> S3 -> DynamoDB as the initial architecture.
- Alternatives considered: asynchronous flow with SQS and worker Lambda.
- Consequences: faster MVP delivery and simpler reasoning, but future refactoring may be needed if PDF generation latency grows.

## 2026-06-11 - Prefer ReportLab for PDF generation

- Context: the MVP must run in Lambda with minimal packaging risk.
- Decision: use ReportLab as the planned PDF engine.
- Alternatives considered: HTML-to-PDF engines.
- Consequences: simpler serverless packaging and deterministic rendering, but more manual layout work.

## 2026-06-11 - Treat the reference PDF as a structural reference only

- Context: the repository contains a real-world budget PDF reference.
- Decision: extract layout and section patterns only, without copying personal or sensitive data into source files.
- Alternatives considered: replicating the source document more literally.
- Consequences: safer documentation and fixtures, with a cleaner opportunity to improve hierarchy and readability.

## 2026-06-11 - Keep Slice 1 under quote_pdf_lambda package

- Context: an alternate local scaffold appeared under a generic `quote_core` package and drifted from the planned SDD path.
- Decision: keep the implementation under `services/quote_pdf_lambda/` so the local slice evolves naturally into the Lambda package used in later slices.
- Alternatives considered: keep `quote_core` and adapt the docs around it.
- Consequences: stronger continuity between planning and implementation, with less renaming later.

## 2026-06-11 - Use explicit section subtotals as authoritative in Slice 1

- Context: the real business documents rely heavily on section-level commercial subtotals, and some rows are descriptive rather than individually priced.
- Decision: when a section declares `subtotal_amount`, that value wins; otherwise totals are computed from priced items.
- Alternatives considered: always compute from items, or validate user subtotal against computed subtotal in every case.
- Consequences: the current model matches the reference quoting style better, but future slices may add optional consistency validation.

## 2026-06-11 - Use explicit section subtotal as commercial authority

- Context: real furniture quotes may contain descriptive rows and commercial subtotals that do not map cleanly to every item row.
- Decision: allow item `unit_price` to be optional; when `subtotal_amount` is present on a section, use it as the authoritative subtotal for totals and PDF display. If absent, calculate from priced items.
- Alternatives considered: require every row to have a price; always compute subtotals only from items; allow both but fail when they differ.
- Consequences: supports realistic MVP quote entry and reference-PDF-style sections, but a later validation mode may be needed to compare entered subtotals against calculated item totals.

## 2026-06-11 - Keep Slice 1 core AWS-free

- Context: the next implementation slice needs a working local vertical path without deployment risk.
- Decision: implement Pydantic models, pure pricing, local sample payload, ReportLab rendering, and a Streamlit-driven local workflow under `services/quote_pdf_lambda` before Lambda/S3/DynamoDB work.
- Alternatives considered: scaffold Lambda and infrastructure at the same time.
- Consequences: faster feedback and safer iteration; integration concerns are deferred to later slices.

## 2026-06-11 - Verify Streamlit and PDF locally before Lambda

- Context: the user wants to direct the PDF construction and UX locally before introducing AWS integration.
- Decision: add a local Streamlit app and a local quote generation service that writes PDFs to the filesystem while reusing the future Lambda domain modules.
- Alternatives considered: wait until the Lambda handler exists, or build a separate one-off local prototype outside the target package.
- Consequences: the UI and renderer can evolve with fast feedback, and later Lambda work can wrap the same validated core instead of replacing it.

## 2026-06-12 - Choose CDK and us-east-1 for infra rollout

- Context: infra implementation started and deployment coordinates had to be locked.
- Decision: use AWS CDK as IaC and set `us-east-1` as the canonical dev region.
- Alternatives considered: Terraform and `sa-east-1`.
- Consequences: infra commands and stack defaults now target CDK/us-east-1; cross-tool ambiguity removed.

## 2026-06-12 - Keep API unauthenticated and no S3 lifecycle for initial dev stack

- Context: user requested fast MVP backend activation while keeping scope minimal.
- Decision: initial stack exposes `POST /quotes` without auth and keeps S3 without lifecycle expiration policies.
- Alternatives considered: API key/JWT auth from day one and lifecycle expiration of generated PDFs.
- Consequences: faster bring-up for dev and integration from Hugging Face, but security hardening and retention policy remain pending decisions before broader usage.

## 2026-06-12 - Host Streamlit on Hugging Face, not EC2

- Context: frontend hosting approach needed alignment with AWS service boundaries.
- Decision: keep Streamlit outside AWS (Hugging Face) and use AWS only for the serverless backend.
- Alternatives considered: EC2-hosted Streamlit.
- Consequences: avoids EC2 complexity/cost and stays aligned with forbidden-service guardrails, while requiring explicit CORS handling for HF origins.

## 2026-06-12 - Package Lambda dependencies with Linux-target build script

- Context: Lambda failed at runtime because direct CDK asset upload did not include required Python dependencies (`pydantic`, `reportlab`).
- Decision: add `scripts/build_lambda_package.py` to build a Linux-compatible deployment artifact into `build/lambda` (manylinux wheels), and point CDK Lambda code asset to that folder.
- Alternatives considered: Docker bundling in CDK (blocked because Docker daemon is unavailable in current environment), Lambda layers, or manual zip assembly.
- Consequences: deployment is now reproducible without Docker daemon, but requires running the package build script before synth/deploy.

## 2026-06-15 - Move contract from sections to single-furniture components

- Context: the new commercial template (`ejemplo-presupuesto-real.xlsx`) uses one furniture product with a components list and one explicit final price instead of sector subtotals.
- Decision: replace `sections` + per-section subtotal model with `components` + `final_price` as the authoritative product amount; keep header/client/footer and additional-items blocks.
- Alternatives considered: maintain backward-compatible dual schema during migration.
- Consequences: simpler domain aligned to current business operation; API payload shape changes and old clients need adaptation.
