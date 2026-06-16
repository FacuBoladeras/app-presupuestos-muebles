# skills/aws-safety-guardrails/SKILL.md

## Skill: AWS Safety Guardrails for Agentic Development

Use this skill whenever the agent creates, modifies, deploys, or destroys AWS infrastructure.

This skill is mandatory when the agent has AWS access through MCP, CLI, CDK, Terraform, SDK, or console automation.

---

## Purpose

Prevent unsafe AWS operations while allowing controlled development of the serverless quote PDF application.

The agent must prioritize:

* Least privilege
* Cost control
* No public data exposure
* No destructive changes without approval
* Reproducible infrastructure
* Human-readable deployment summaries

---

## Allowed project scope

The agent may operate only on resources matching:

```text
Project: melamina-budget-app
Environment: dev
Resource prefix: melamina-budget-dev
```

Every managed resource must have tags:

```text
Project=melamina-budget-app
Environment=dev
ManagedBy=agent
Owner=human
```

Resources outside this scope are read-only unless the human explicitly approves otherwise.

---

## Allowed AWS services

Allowed for MVP:

* Lambda
* API Gateway HTTP API
* S3
* DynamoDB
* CloudWatch Logs
* IAM roles and policies required for the app
* AWS Budgets or CloudWatch alarms for cost visibility

Anything else requires human approval.

---

## Forbidden actions

The agent must never:

* Attach AdministratorAccess.
* Create IAM users.
* Create access keys.
* Create public S3 buckets.
* Disable S3 Block Public Access.
* Add public bucket policies.
* Add `Principal: "*"` to data resources.
* Add `Action: "*"` and `Resource: "*"` policies.
* Create VPC/NAT resources unless approved.
* Create EC2, RDS, ECS, EKS, or OpenSearch unless approved.
* Delete S3 buckets with data.
* Delete DynamoDB tables with data.
* Schedule KMS key deletion.
* Modify billing settings unless approved.
* Deploy to production unless approved.
* Store secrets in code, docs, memory, logs, or test payloads.

---

## Required identity checks

Before any AWS operation, run:

```bash
aws sts get-caller-identity
aws configure get region
```

Then report:

```text
AWS identity check:
- Account:
- Arn:
- Region:
- Profile:
```

If the account, role, or region is unexpected, stop.

---

## Required pre-deploy process

Before deployment:

1. Run tests.
2. Run linting.
3. Run infrastructure validation.
4. Generate a diff or plan.
5. Summarize changes.
6. Ask for human approval.

For CDK:

```bash
cd infra/cdk
cdk synth
cdk diff
```

For Terraform:

```bash
cd infra/terraform
terraform fmt
terraform validate
terraform plan
```

The agent must not deploy until the human explicitly approves.

---

## Required pre-deploy summary

The agent must produce this summary:

```text
Pre-deploy safety report

AWS:
- Account:
- Region:
- Profile/role:
- Stage:

Infrastructure:
- Stack name:
- Resources to create:
- Resources to modify:
- Resources to delete:

Security:
- IAM roles created:
- IAM policies added:
- Wildcard permissions:
- Public resources:
- S3 block public access:
- Encryption:
- Log retention:

Cost:
- Potentially persistent resources:
- Potential high-cost resources:
- Estimated cost risk: low / medium / high

Rollback:
- Rollback command:
- Manual cleanup notes:

Approval required:
- yes
```

---

## IAM policy rules

IAM policies must be resource-scoped.

Allowed examples:

* Lambda can write logs to its own log group.
* Lambda can put/get objects only in the project S3 bucket.
* Lambda can generate presigned URLs only for project objects.
* Lambda can write/read only the project DynamoDB table.

Forbidden examples:

```json
{
  "Action": "*",
  "Resource": "*"
}
```

```json
{
  "Action": "s3:*",
  "Resource": "*"
}
```

```json
{
  "Action": "iam:*",
  "Resource": "*"
}
```

---

## S3 rules

The PDF bucket must:

* Be private.
* Have Block Public Access enabled.
* Use server-side encryption.
* Have versioning disabled or enabled by explicit decision.
* Have lifecycle expiration for generated PDFs if appropriate.
* Never serve files publicly.
* Use presigned URLs for temporary access.

Recommended object pattern:

```text
quotes/{year}/{month}/{quote_id}.pdf
```

---

## Lambda rules

Lambda functions must:

* Have a specific execution role.
* Have only required permissions.
* Use environment variables for bucket/table names.
* Avoid secrets unless stored in AWS Secrets Manager.
* Have timeout and memory explicitly configured.
* Have structured logging.
* Avoid logging full quote payloads.
* Return stable error responses.

---

## API Gateway rules

API Gateway must:

* Expose only required endpoints.
* Enable CORS only for known origins when possible.
* Use an API key or Cognito/JWT authorization for non-local deployments.
* Apply throttling if using API keys or usage plans.
* Avoid open unauthenticated production endpoints.

MVP allowed endpoint:

```text
POST /quotes
```

Optional later endpoints:

```text
GET /quotes/{quote_id}
GET /quotes/{quote_id}/download-url
```

---

## DynamoDB rules

The metadata table must:

* Use a project-specific name.
* Store only quote metadata.
* Avoid unnecessary personal data.
* Use quote_id as the primary key.
* Optionally use TTL for temporary records.
* Never store generated PDF bytes.

Suggested fields:

```text
quote_id
created_at
client_name
pdf_key
status
total_ars
total_usd
stage
```

---

## Logging rules

Logs must include:

* request_id
* quote_id, when available
* status
* error category
* duration

Logs must not include:

* Full client data
* Full quote payload
* Presigned URLs
* Secrets
* Tokens
* AWS credentials

---

## Cost guardrails

The agent must flag cost risk if the diff includes:

* NAT Gateway
* EC2
* RDS
* OpenSearch
* CloudFront
* KMS custom keys
* High log retention
* Large provisioned DynamoDB capacity

For the MVP, cost risk should remain low.

---

## Destructive operation protocol

Before any destructive action:

1. Identify exact resources.
2. Confirm they are tagged for this project.
3. Confirm environment is dev.
4. Confirm data impact.
5. Provide rollback or backup plan.
6. Ask for explicit human approval.

The agent must not delete resources automatically.

---

## Incident stop conditions

Stop immediately if:

* Credentials appear in source code.
* A bucket becomes public.
* The AWS account is not the expected account.
* The region is not the expected region.
* A plan contains unapproved services.
* A policy contains broad admin permissions.
* The deployment wants to delete data resources.
* The app would expose PDFs without authentication or presigned URLs.

---

## Completion criteria

This skill is complete when:

* Infrastructure uses least privilege.
* S3 bucket is private.
* Public access is blocked.
* Lambda role is scoped to required resources.
* API endpoint has an authentication/throttling plan.
* Logs are retained for a defined period.
* Pre-deploy report is produced before every deployment.
* Human approval happens before deploy.
