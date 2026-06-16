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
- Which exact Hugging Face Space origin will be allowlisted in API Gateway CORS when moving beyond `*`?

## Deployment Questions

- Confirm whether to run CDK bootstrap in account `381492288049` for `us-east-1` now.
- Confirm whether user-level credentials (`arn:aws:iam::381492288049:user/Facundo`) should be replaced by a deploy role before first production-like deployment.
