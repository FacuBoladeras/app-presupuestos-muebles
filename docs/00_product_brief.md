# Product Brief

## Product

Melamina Budget PDF App is an MVP for creating professional furniture quote PDFs for a custom melamine furniture business.

## Problem

The business needs a simple way to capture quote data, validate it, generate a professional PDF, store it securely, and share it through a temporary download link without manual document assembly.

## Primary User

- Internal operator preparing customer budgets.

## Target Outcome

- The operator completes a quote from a Streamlit interface.
- The system validates the request.
- The backend generates a professional PDF.
- The PDF is stored privately in S3.
- Metadata is stored in DynamoDB.
- The operator receives a temporary download URL.

## MVP Scope

### In Scope

- Streamlit data entry UI.
- Quote payload validation with Pydantic.
- Currency-aware subtotal and total calculations.
- Professional PDF generation based on structured sections.
- AWS Lambda processing.
- Private S3 storage for generated PDFs.
- DynamoDB metadata persistence.
- API Gateway HTTP endpoint for quote submission.
- Automated tests for models, pricing, PDF rendering, Lambda contract, and infrastructure safety.

### Out of Scope

- Multi-tenant SaaS.
- Public customer portal.
- Payment processing.
- CRM or inventory modules.
- Real-time collaboration.
- AI pricing recommendations.
- WhatsApp automation.

## Business Constraints

- The PDF must preserve the business intent of the reference document while improving readability and visual hierarchy.
- Client-sensitive data must not be committed, logged in full, or used in sample fixtures.
- Infrastructure must remain minimal, secure, and reproducible.

## Success Criteria

- Quote submission works end-to-end from Streamlit to AWS.
- Generated PDFs are readable, deterministic for fixed inputs, and professionally formatted.
- No public bucket or public PDF access exists.
- IAM permissions stay least-privilege.
- Required planning, memory, and runbook documents remain updated.

## Delivery Strategy

The project will be delivered in small vertical slices, starting with local schema validation and PDF generation before adding AWS persistence, API integration, metadata storage, and security hardening.
