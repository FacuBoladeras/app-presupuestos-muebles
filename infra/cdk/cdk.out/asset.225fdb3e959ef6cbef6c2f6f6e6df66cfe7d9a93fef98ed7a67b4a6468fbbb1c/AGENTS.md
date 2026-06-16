# AGENTS.md

## Project: Melamina Budget PDF App

This repository contains an end-to-end quote generation system for a custom melamine furniture business.

The application captures quote data through a Streamlit interface and sends structured data to an AWS serverless backend. The backend validates the request, calculates totals, generates a professional PDF quote, stores it privately in S3, stores metadata in DynamoDB, and returns a temporary download URL.

The system must be simple, secure, reproducible, and agent-friendly.

---

## Core goals

1. Build a working MVP for generating furniture budget PDFs.
2. Use Streamlit for data entry.
3. Use AWS serverless services for processing and storage.
4. Generate professional PDF documents based on structured quote data.
5. Keep infrastructure minimal and secure.
6. Use SDD: specification-driven development.
7. Maintain agentic memory across development sessions.
8. Prevent unsafe AWS operations when the agent has MCP permissions.

---

## Expected MVP behavior

The user opens the Streamlit app and enters:

* Client name
* Date
* Quote validity date
* Project/location notes
* Business/company data
* Furniture line/material
* General technical description
* Sections/sectors, for example:

  * Sector coccion
  * Sector pileta
  * Alacenas
  * Mesada
  * Isla
  * Adicionales
* Items per section:

  * Code
  * Quantity
  * Description
  * Unit price
  * Currency
  * Optional notes
* Payment conditions
* Commercial terms
* Delivery conditions
* Installation conditions

The app sends a JSON payload to AWS.

The backend returns:

* quote_id
* generated PDF filename
* S3 object key
* temporary presigned download URL
* total summary by currency

---

## Reference PDF behavior

The provided example quote contains:

* Header with brand/logos/date
* Client/comitente field
* Technical description
* Furniture sections
* Tables with code, quantity, description
* Subtotal rows
* Additional items
* Payment methods
* Important conditions

The new PDF must preserve the same business intent but improve layout quality, hierarchy, spacing, readability, typography, and professional presentation.

---

## Non-goals for MVP

Do not build these unless explicitly requested:

* Multi-tenant SaaS
* Public customer portal
* Payment processing
* Inventory management
* CRM
* Complex authentication system
* Real-time collaborative editing
* AI pricing recommendations
* Automated WhatsApp sending
* Production-grade accounting module

---

## Architecture

Preferred MVP architecture:

```text
Streamlit UI
  -> API Gateway HTTP API
  -> Lambda: generate_quote_pdf
  -> S3 private bucket for PDFs
  -> DynamoDB table for quote metadata
  -> CloudWatch Logs
```

Optional later architecture:

```text
Streamlit UI
  -> API Gateway
  -> Lambda create_quote_job
  -> SQS queue
  -> Lambda pdf_worker
  -> S3
  -> DynamoDB
```

Use the synchronous architecture first unless PDF generation becomes slow or unreliable.

---

## AWS services allowed

The agent may create and modify only the following AWS service types:

* Lambda
* API Gateway HTTP API
* S3
* DynamoDB
* CloudWatch Logs
* IAM roles and policies strictly required for the above
* AWS Budgets or alarms, if explicitly implemented for cost safety
* KMS only if explicitly requested; otherwise use S3 managed encryption

---

## AWS services forbidden unless the human approves

The agent must not create or modify:

* VPCs
* NAT Gateways
* EC2 instances
* ECS clusters
* EKS clusters
* RDS databases
* OpenSearch clusters
* Public S3 buckets
* CloudFront distributions
* Route 53 records
* ACM certificates
* KMS key deletion schedules
* IAM users
* Organization-level resources
* Production resources outside the declared stack prefix

---

## Environment constraints

Default environment:

* AWS account: development account only
* AWS region: us-east-1 or sa-east-1, to be confirmed
* Resource prefix: melamina-budget-dev
* Deployment stage: dev

Every AWS resource must include tags:

* Project=melamina-budget-app
* Environment=dev
* ManagedBy=agent
* Owner=human

No resource may be deployed without these tags.

---

## Security rules

The agent must follow these rules:

1. Never use AdministratorAccess.
2. Never create wildcard IAM policies such as Action="*" and Resource="*".
3. Never create public S3 buckets.
4. Never disable S3 block public access.
5. Never hardcode AWS credentials.
6. Never store secrets in source code.
7. Never log full customer personal data.
8. Never log full quote payloads in production mode.
9. Never expose S3 objects publicly.
10. Use presigned URLs for temporary PDF access.
11. Use least-privilege IAM policies.
12. Lambda can only read/write the exact S3 bucket and allowed prefixes.
13. Lambda can only access the exact DynamoDB table required.
14. CloudWatch log retention must be explicitly configured.
15. Any destructive operation requires human confirmation.
16. The agent must run a diff/plan before deployment.
17. The agent must summarize all infrastructure changes before applying them.
18. The agent must stop if a requested action violates this file.

---

## Mandatory pre-deploy checklist

Before any deployment, the agent must produce:

```text
Pre-deploy summary:
- AWS profile:
- AWS account id:
- AWS region:
- Stack name:
- Resources to create:
- Resources to modify:
- Resources to delete:
- IAM permissions added:
- Public exposure:
- Estimated cost risk:
- Rollback plan:
```

The agent must then run:

```bash
cd infra/cdk
cdk synth
cdk diff
```

or the equivalent Terraform commands:

```bash
terraform fmt
terraform validate
terraform plan
```

No deployment is allowed until the human approves the diff/plan.

---

## Required SDD workflow

The agent must follow this order:

1. Read `memory/PROJECT_CONTEXT.md`.
2. Read open questions from `memory/OPEN_QUESTIONS.md`.
3. Update or create the product brief.
4. Write requirements before implementation.
5. Write data contracts before Lambda implementation.
6. Write PDF layout specification before PDF implementation.
7. Write infrastructure design before CDK/Terraform implementation.
8. Implement small vertical slices.
9. Add tests.
10. Update memory after each meaningful change.

---

## Required documents

The following files must exist and stay updated:

```text
docs/00_product_brief.md
docs/01_requirements.md
docs/02_architecture.md
docs/03_data_contract.md
docs/04_pdf_layout_spec.md
docs/05_security_model.md
docs/06_deployment_runbook.md
memory/PROJECT_CONTEXT.md
memory/CHANGELOG_AGENT.md
memory/DECISIONS.md
memory/OPEN_QUESTIONS.md
```

---

## Agentic memory rules

After every development session, update:

### `memory/PROJECT_CONTEXT.md`

Include stable project context only:

* Architecture
* Stack
* Business assumptions
* Data model decisions
* PDF layout decisions
* AWS account/stage assumptions
* Known constraints

### `memory/CHANGELOG_AGENT.md`

Include chronological changes:

* Date
* Files modified
* What changed
* Tests run
* Deployment status

### `memory/DECISIONS.md`

Include architectural decisions:

* Decision
* Context
* Alternatives considered
* Consequences

### `memory/OPEN_QUESTIONS.md`

Include unresolved questions:

* Business questions
* Pricing questions
* Security questions
* Deployment questions

Do not store secrets, credentials, tokens, client private data, or real quote payloads in memory.

---

## Data contract

The Lambda must accept a JSON object similar to:

```json
{
  "client": {
    "name": "Gabriel Bernabe",
    "phone": "",
    "email": "",
    "address": ""
  },
  "quote": {
    "date": "2026-05-13",
    "valid_until": "2026-05-28",
    "currency_default": "ARS",
    "notes": ""
  },
  "business": {
    "name": "Stilo Amoblamiento",
    "slogan": "Trabajando a medida",
    "city": "Parana, Entre Rios",
    "logo_key": null
  },
  "technical_description": [
    "Amoblamiento a medida en melamina 18 mm",
    "Interiores en melamina blanca",
    "Cantos PVC reforzados",
    "Herrajes y manijones segun linea seleccionada"
  ],
  "sections": [
    {
      "title": "Sector coccion",
      "description": "Amoblamiento bajo mesada para horno y anafe",
      "items": [
        {
          "code": "B50",
          "quantity": 1,
          "description": "Bajo mesada de 0,50 mts con una puerta de abrir y estante interior",
          "unit_price": 0,
          "currency": "ARS"
        }
      ],
      "subtotal_label": "Amoblamiento Sector coccion",
      "subtotal_amount": 2545500,
      "currency": "ARS"
    }
  ],
  "additional_items": [
    {
      "description": "Cubiertero 90 cms",
      "amount": 55000,
      "currency": "ARS"
    }
  ],
  "payment_terms": [
    "Contado / transferencia",
    "Cheques a coordinar",
    "Tarjetas de credito y debito"
  ],
  "commercial_terms": [
    "Las medidas seran verificadas en obra por el sector tecnico.",
    "Los cambios posteriores a la confirmacion pueden modificar costos y plazos.",
    "La instalacion no incluye trabajos de albanileria, electricidad ni sanitarios."
  ]
}
```

The final schema must be implemented with Pydantic and tested with valid and invalid payloads.

---

## PDF design requirements

The PDF must be professional and readable.

Required sections:

1. Header

   * Business name/logo
   * Quote number
   * Date
   * Validity
2. Client block

   * Client name
   * Contact fields if available
3. Project summary
4. Technical description
5. Budget sections

   * One table per section
   * Columns: code, quantity, description, amount if applicable
6. Subtotals

   * Clearly separated
   * Currency-aware
7. Additional items
8. Total summary

   * Totals by currency
   * Optional grand total only if currency conversion is provided
9. Payment terms
10. Important conditions
11. Signature or acceptance block

Rules:

* Do not overcrowd the page.
* Use consistent margins.
* Use page numbers.
* Use a clear visual hierarchy.
* Avoid tiny font sizes.
* Avoid broken rows across pages when possible.
* Long descriptions must wrap cleanly.
* Currency formatting must be local: `$ 1.234.567` and `U$S 1.750`.
* PDFs must be generated deterministically for tests when using fixed input.

---

## Suggested implementation stack

Python:

* streamlit
* requests
* pydantic
* boto3
* reportlab
* pytest
* moto or local unit mocks where useful
* ruff
* mypy optional

AWS:

* Lambda Python runtime
* API Gateway HTTP API
* S3 private bucket
* DynamoDB
* CloudWatch Logs
* CDK or Terraform

PDF:

* Prefer ReportLab for Lambda simplicity.
* Avoid heavy HTML-to-PDF engines in the MVP unless packaging is tested.
* Create reusable layout components:

  * Header
  * Client block
  * Section table
  * Subtotal row
  * Terms block
  * Footer

---

## Testing requirements

Minimum tests:

```text
Unit tests:
- currency formatting
- subtotal calculations
- Pydantic validation
- quote id generation
- PDF renderer returns non-empty bytes

Contract tests:
- sample payload validates
- invalid payload fails cleanly
- Lambda response shape is stable

PDF tests:
- sample PDF generated
- file size > minimum threshold
- expected text exists in extracted PDF text
- no exception for long descriptions

Infrastructure tests:
- S3 bucket is not public
- S3 block public access enabled
- Lambda role does not use wildcard admin permissions
- CloudWatch retention is set
- DynamoDB table name is stage-specific
```

---

## Development order

Use small vertical slices:

### Slice 1: Local PDF generation

* Create sample JSON
* Validate with Pydantic
* Generate local PDF
* Add tests

### Slice 2: Lambda handler

* Accept event
* Validate payload
* Generate PDF bytes
* Return mocked response locally
* Add tests

### Slice 3: S3 persistence

* Store PDF in private S3 bucket
* Return object key
* Add presigned URL generation

### Slice 4: API Gateway integration

* Add HTTP endpoint
* Test request from local script
* Test request from Streamlit

### Slice 5: DynamoDB metadata

* Store quote metadata
* Add quote status and created_at

### Slice 6: Streamlit UX

* Create forms
* Preview data
* Submit to API
* Show download link

### Slice 7: Security hardening

* Least privilege IAM
* Log retention
* Tags
* Security tests
* Predeploy checklist

---

## Deployment rules

The agent may deploy only after:

1. Tests pass.
2. Lint passes.
3. CDK/Terraform synth passes.
4. Diff/plan is shown.
5. Human approves deployment.

The agent must not run deploy commands automatically after generating a plan.

Allowed deploy command after approval:

```bash
cd infra/cdk
cdk deploy
```

or:

```bash
cd infra/terraform
terraform apply
```

---

## Stop conditions

The agent must stop and ask for human approval if:

* It needs broader AWS permissions.
* It needs to create public resources.
* It needs to delete resources.
* It needs access to production.
* It needs to change IAM boundaries.
* It detects unexpected existing infrastructure.
* It cannot determine the AWS account id or region.
* The CDK/Terraform diff includes resources outside the project prefix.
* The PDF generator requires native system dependencies not yet validated for Lambda.

---

## Definition of done for MVP

The MVP is complete when:

* Streamlit can submit a quote.
* Lambda validates the payload.
* Lambda generates a professional PDF.
* PDF is stored privately in S3.
* Metadata is stored in DynamoDB.
* User receives a temporary download URL.
* Tests pass.
* Infrastructure is reproducible from code.
* No public bucket exists.
* IAM policies are least-privilege.
* Memory files are updated.
* Deployment runbook exists.

## Reference PDF rule

The original uploaded quote PDF may be used only as a business and layout reference.

The agent must not:
- Copy personal client data into source code.
- Hardcode client names, dates, prices, or business-sensitive terms.
- Commit non-anonymized real client PDFs to a public repository.
- Treat the reference PDF as a runtime dependency.

The agent may:
- Extract structural requirements from the PDF.
- Create anonymized sample payloads.
- Create a professional layout inspired by the reference.
- Store generated test PDFs as golden outputs.