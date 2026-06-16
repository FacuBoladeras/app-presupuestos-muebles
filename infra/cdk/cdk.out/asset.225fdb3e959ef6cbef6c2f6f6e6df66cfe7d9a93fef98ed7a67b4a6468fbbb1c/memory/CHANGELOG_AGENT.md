# Agent Changelog

## 2026-06-12 - CDK infra foundation + Lambda AWS wrapper

- Files modified: `docs/07_infrastructure_design.md`, `services/quote_pdf_lambda/handler.py`, `services/quote_pdf_lambda/storage.py`, `tests/contract/test_lambda_contract.py`, `requirements.txt`, `infra/cdk/app.py`, `infra/cdk/cdk.json`, `infra/cdk/requirements.txt`, `infra/cdk/README.md`, `infra/cdk/stacks/__init__.py`, `infra/cdk/stacks/melamina_budget_stack.py`, `docs/06_deployment_runbook.md`, `memory/PROJECT_CONTEXT.md`, `memory/OPEN_QUESTIONS.md`, `memory/DECISIONS.md`, `memory/CHANGELOG_AGENT.md`
- What changed: added infrastructure design doc, implemented Lambda handler/storage integration for S3+DynamoDB, added contract tests, created full CDK stack (API Gateway HTTP API + Lambda + private S3 + DynamoDB + log retention + mandatory tags), tightened IAM to resource-scoped actions, and updated project memory/runbook context.
- Tests run: `python -m pytest tests/unit tests/contract`, `python -m py_compile services/quote_pdf_lambda/handler.py services/quote_pdf_lambda/storage.py`, `cdk synth`, `cdk diff`, `aws cloudformation describe-stacks --stack-name CDKToolkit --region us-east-1`.
- Deployment status: not started (explicit approval pending; account not bootstrapped yet).

## 2026-06-12 - Checkpoint de relevamiento

- Files modified: `README.md`, `memory/PROJECT_CONTEXT.md`, `memory/CHANGELOG_AGENT.md`
- What changed: audited the current repository state, verified that Slice 1 local remains the active implementation, documented that unit tests pass, corrected the documented sample PDF output path, and recorded that AWS handler/storage/infra files do not exist yet.
- Tests run: `python -m pytest tests/unit`, `python scripts/render_sample_pdf.py`
- Deployment status: not started.

## 2026-06-11

- Files modified: `docs/00_product_brief.md`, `docs/01_requirements.md`, `docs/02_architecture.md`, `docs/03_data_contract.md`, `docs/04_pdf_layout_spec.md`, `docs/05_security_model.md`, `docs/06_deployment_runbook.md`, `memory/PROJECT_CONTEXT.md`, `memory/CHANGELOG_AGENT.md`, `memory/DECISIONS.md`, `memory/OPEN_QUESTIONS.md`
- What changed: created the initial SDD planning baseline and project memory files from the constraints in `AGENTS.md` and the reference PDF structure.
- Tests run: none.
- Deployment status: not started.

## 2026-06-11

- Files modified: `services/quote_pdf_lambda/models.py`, `services/quote_pdf_lambda/pricing.py`, `services/quote_pdf_lambda/pdf_renderer.py`, `services/quote_pdf_lambda/sample_payloads/basic_quote.json`, `scripts/render_sample_pdf.py`, `tests/conftest.py`, `tests/unit/test_models.py`, `tests/unit/test_pricing.py`, `tests/unit/test_pdf_renderer.py`, `tests/unit/test_pricing_formatting.py`, `docs/03_data_contract.md`, `README.md`, `memory/PROJECT_CONTEXT.md`, `memory/CHANGELOG_AGENT.md`, `memory/DECISIONS.md`, `memory/OPEN_QUESTIONS.md`
- What changed: removed the off-plan local scaffold and replaced it with a Slice 1 implementation aligned to the original SDD package layout, test structure, sample payload location, and PDF rendering direction.
- Tests run: `python scripts/render_sample_pdf.py`.
- Deployment status: not started.

## 2026-06-11 - Slice 1 local PDF core

- Files modified: `services/__init__.py`, `services/quote_core/__init__.py`, `services/quote_core/models.py`, `services/quote_core/currency.py`, `services/quote_core/pricing.py`, `services/quote_core/pdf_renderer.py`, `samples/quote_payload.json`, `scripts/render_sample_pdf.py`, `tests/conftest.py`, `tests/test_currency.py`, `tests/test_models.py`, `tests/test_pricing.py`, `tests/test_pdf_renderer.py`, `memory/PROJECT_CONTEXT.md`, `memory/DECISIONS.md`, `memory/CHANGELOG_AGENT.md`.
- What changed: added AWS-free local core with Pydantic validation, currency formatting, pure totals, ReportLab PDF rendering, anonymized sample payload, sample render script, and pytest test files.
- Tests run: direct Python smoke checks only; `pytest` is not installed in the current environment.
- Deployment status: not started.

## 2026-06-11 - Local Streamlit workflow and verified tests

- Files modified: `app/streamlit_app/main.py`, `services/quote_pdf_lambda/local_service.py`, `scripts/render_sample_pdf.py`, `tests/unit/test_local_service.py`, `requirements.txt`, `requirements-dev.txt`, `README.md`, `docs/02_architecture.md`, `memory/PROJECT_CONTEXT.md`, `memory/CHANGELOG_AGENT.md`, `memory/DECISIONS.md`
- What changed: added a fully local Streamlit workflow, a local quote generation service, dependency manifests, and an extra test covering filesystem PDF generation without Lambda.
- Tests run: `python scripts/render_sample_pdf.py`, `python -m pytest tests/unit`, `python -m py_compile app/streamlit_app/main.py services/quote_pdf_lambda/local_service.py`.
- Deployment status: not started.

## 2026-06-11 - Rudimentary PDF fallback in Streamlit

- Files modified: `app/streamlit_app/main.py`, `services/quote_pdf_lambda/local_service.py`, `tests/unit/test_local_service.py`, `README.md`
- What changed: added a fallback path that can coerce incomplete UI input into a minimal valid payload and generate a rudimentary PDF draft from Streamlit even when mandatory fields are still missing.
- Tests run: `python -m pytest tests/unit`, `python -m py_compile app/streamlit_app/main.py services/quote_pdf_lambda/local_service.py`.
- Deployment status: not started.

## 2026-06-11 - UI polish and PDF presentation refinement

- Files modified: `app/streamlit_app/main.py`, `services/quote_pdf_lambda/pdf_renderer.py`, `README.md`
- What changed: improved the local Streamlit workspace with visual styling, draft metrics, commercial preview panels, and friendlier table editors; refined the PDF with a stronger intro band, better client/project blocks, note block, styled section headers, enhanced totals presentation, and cleaner visual hierarchy.
- Tests run: `python scripts/render_sample_pdf.py`, `python -m pytest tests/unit`, `python -m py_compile app/streamlit_app/main.py services/quote_pdf_lambda/pdf_renderer.py`.
- Deployment status: not started.
