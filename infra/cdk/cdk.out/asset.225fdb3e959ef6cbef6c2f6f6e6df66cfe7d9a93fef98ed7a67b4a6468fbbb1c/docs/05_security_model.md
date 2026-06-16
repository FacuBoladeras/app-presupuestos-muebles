# Security Model

## Security Goals

- Keep generated PDFs private.
- Prevent privilege escalation in AWS.
- Avoid exposure of customer-sensitive data.
- Make deployments reviewable and reversible.

## Data Classification

### Sensitive Operational Data

- Client name and contact data.
- Quote commercial content.
- Presigned URLs.

### Non-Sensitive Operational Metadata

- Quote identifier.
- Processing status.
- Aggregate totals by currency.
- Object key paths.

## Storage Rules

### S3

- Bucket must remain private.
- Block Public Access must be enabled.
- Server-side encryption must be enabled.
- Access must happen through presigned URLs only.

### DynamoDB

- Store metadata only.
- Do not store PDF bytes.
- Minimize personal data to what is operationally necessary.

## IAM Rules

- No `AdministratorAccess`.
- No wildcard `Action: "*"` with `Resource: "*"`.
- Lambda role permissions must be scoped to the project bucket, table, and log group.
- Any broader permission boundary requires explicit human approval.

## Logging Rules

- Log request_id, quote_id, status, error category, and duration.
- Do not log full payloads.
- Do not log presigned URLs.
- Do not log credentials or secrets.

## Deployment Guardrails

- Allowed services are limited to Lambda, API Gateway HTTP API, S3, DynamoDB, CloudWatch Logs, and strictly necessary IAM.
- No deployment without test results, infra validation, diff/plan review, and human approval.
- No destructive operations without explicit confirmation.

## Environment Assumptions

- Stage: `dev`.
- Resource prefix: `melamina-budget-dev`.
- Tags required on every managed resource:
  - `Project=melamina-budget-app`
  - `Environment=dev`
  - `ManagedBy=agent`
  - `Owner=human`

## Known Security Open Questions

- Which API authentication strategy will be used outside local development.
- Whether S3 lifecycle expiration should be enabled for generated PDFs.
- Which region will be the canonical dev region: `us-east-1` or `sa-east-1`.
