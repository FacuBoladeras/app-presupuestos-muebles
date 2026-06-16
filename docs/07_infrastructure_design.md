# Infrastructure Design (CDK)

## Objective

Provision a secure, minimal, reproducible AWS backend for quote PDF generation using CDK in `us-east-1`, while keeping Streamlit hosted on Hugging Face.

## Scope

In scope (MVP):

- API Gateway HTTP API (`POST /quotes`)
- Lambda `generate_quote_pdf`
- Private S3 bucket for generated PDFs
- DynamoDB table for quote metadata
- CloudWatch log retention
- IAM least-privilege role/policies required for the above

Out of scope for this phase:

- EC2/VPC/NAT/ECS/EKS/RDS/OpenSearch
- API authentication
- S3 lifecycle expiration

## Deployment Coordinates

- Stage: `dev`
- Region: `us-east-1`
- Prefix: `melamina-budget-dev`
- Required tags:
  - `Project=melamina-budget-app`
  - `Environment=dev`
  - `ManagedBy=agent`
  - `Owner=human`

## Architecture

```text
Hugging Face Streamlit UI
  -> API Gateway HTTP API (POST /quotes)
  -> Lambda generate_quote_pdf
      -> S3 private bucket (PDF bytes)
      -> DynamoDB table (metadata)
  -> presigned URL response
```

## Resource Design

### S3 Bucket

- Private only
- Block Public Access enabled
- S3 managed encryption
- TLS enforcement
- No lifecycle policy in this phase
- No public read/write policies

### DynamoDB Table

- Table name stage-prefixed
- PK: `quote_id` (string)
- Billing mode: on-demand
- Stores metadata only (no PDF bytes)

### Lambda

- Python 3.12
- Explicit timeout and memory
- Structured logs with retention
- Environment vars for bucket/table/stage
- No full payload logging

### API Gateway HTTP API

- Single route: `POST /quotes`
- Lambda proxy integration
- CORS enabled for MVP development compatibility (to be tightened once final HF origin is fixed)

## IAM Strategy

Lambda role permissions are resource-scoped:

- S3: put/get on project bucket only
- DynamoDB: put/get on project table only
- Logs: write to function log group only

Forbidden:

- `Action: "*"`
- `Resource: "*"`
- admin policies

## Error Handling Contract

Lambda returns stable response shapes:

- `200 generated` for success
- `400 validation_error` for invalid payload
- `500 pdf_generation_error` or `storage_error` for processing issues

No stack traces in API responses.

## Operational Guardrails

Before deploy:

1. `aws sts get-caller-identity`
2. `aws configure get region`
3. Run tests + lint
4. `cdk synth`
5. `cdk diff`
6. Present pre-deploy summary
7. Wait for human approval

No deploy until explicit approval.
