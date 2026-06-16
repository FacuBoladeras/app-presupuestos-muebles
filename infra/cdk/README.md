# CDK Infrastructure

## Stack

- App entrypoint: `infra/cdk/app.py`
- Stack class: `infra/cdk/stacks/melamina_budget_stack.py`
- Default context: stage `dev`, prefix `melamina-budget-dev`, region `us-east-1`

## Provisioned resources

- API Gateway HTTP API (`POST /quotes`)
- Lambda `melamina-budget-dev-generate-quote-pdf`
- Private S3 bucket for PDFs
- DynamoDB metadata table
- CloudWatch log group with 30-day retention

## Safety workflow

Build Lambda package (Linux-compatible dependencies) from repo root:

```bash
python scripts/build_lambda_package.py
```

Run from `infra/cdk`:

```bash
cdk synth
cdk diff
```

### Bootstrap note

If the account has no CDK bootstrap stack, run (only with explicit human approval):

```bash
cdk bootstrap aws://<ACCOUNT_ID>/us-east-1
```

Do not deploy until diff is reviewed and approved.

## Current environment status

- Account `381492288049` is already bootstrapped in `us-east-1`.
- Stack `MelaminaBudgetStack-dev` is deployed.
