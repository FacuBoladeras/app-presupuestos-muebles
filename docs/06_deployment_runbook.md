# Deployment Runbook

## Purpose

Provide a repeatable and safe deployment workflow for the Melamina Budget PDF App.

## Preconditions

- Development only.
- Expected resource prefix: `melamina-budget-dev`.
- Human approval is mandatory before deploy.

## Required Identity Check

Run before any AWS operation:

```bash
aws sts get-caller-identity
aws configure get region
```

Report:

```text
AWS identity check:
- Account:
- Arn:
- Region:
- Profile:
```

Stop if account, role, or region is unexpected.

## Pre-Deploy Checklist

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

## Validation Steps

### Application Validation

- Run unit tests.
- Run contract tests.
- Run PDF-focused tests.
- Run linting.

### Infrastructure Validation

If using CDK:

```bash
cd infra/cdk
cdk synth
cdk diff
```

If using Terraform:

```bash
cd infra/terraform
terraform fmt
terraform validate
terraform plan
```

## Approval Gate

- Present the pre-deploy summary.
- Present the diff/plan.
- Wait for explicit human approval.

## Deployment

Allowed only after approval.

CDK:

```bash
cd infra/cdk
cdk deploy
```

Terraform:

```bash
cd infra/terraform
terraform apply
```

## Post-Deploy Verification

- Confirm the API endpoint is reachable.
- Submit a sample quote.
- Verify PDF generation.
- Verify S3 object privacy.
- Verify DynamoDB metadata entry.
- Verify presigned URL behavior.
- Verify CloudWatch logs and retention.

## Rollback Notes

- Rollback command depends on the chosen IaC tool.
- Any rollback that deletes persistent data requires explicit human confirmation.
- Never perform destructive cleanup automatically.

## Current Status

- Deployment tool selected: CDK.
- Region selected for dev: `us-east-1`.
- Infrastructure code exists under `infra/cdk/` and can be synthesized/diffed.
- CDK bootstrap completed in account `381492288049` (`CDKToolkit` created).
- Dev stack deployed: `MelaminaBudgetStack-dev`.
- API smoke test verified `POST /quotes` end-to-end to S3 + DynamoDB.
