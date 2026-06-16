# Open Questions

## Business Questions

- Which fields are mandatory in the operator UI besides the obvious core ones?
- Should `project_summary` be a single free-text block or a structured group of location/project fields?
- Is the signature/acceptance block mandatory for the MVP or optional?

## Pricing Questions

- Are there any legitimate cases where a section has descriptive rows without unit prices?
- Will exchange-rate support ever be allowed for a future global total?

## Security Questions

- What authentication strategy will protect the API outside local development?
- Should generated PDFs expire automatically from S3 after a defined retention period?

## Deployment Questions

- Which IaC tool will be used: CDK or Terraform?
- Which AWS region is the canonical dev region: `us-east-1` or `sa-east-1`?
- What is the approved development AWS account ID and profile name?
