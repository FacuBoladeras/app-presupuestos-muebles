# PDF Layout Specification

## Objective

Produce a professional, readable PDF budget inspired by the business structure of the reference document without copying client data or relying on the original PDF as a runtime asset.

## Page Setup

- Page size: A4.
- Margins: consistent and generous enough for print readability.
- Footer: page number on every page.
- Header: business identity, quote number, quote date, and validity.

## Required Content Blocks

1. Header
2. Client block
3. Project summary
4. Technical description
5. Budget sections
6. Section subtotals
7. Additional items
8. Totals by currency
9. Payment terms
10. Important conditions
11. Signature or acceptance block

## Visual Hierarchy

- Business and quote identity should be immediately visible.
- Section titles should clearly separate furniture sectors.
- Tables should privilege readability over decoration.
- Totals must stand out without dominating the document.

## Table Rules

- One table per section.
- Core columns: code, quantity, description, amount.
- Long descriptions must wrap cleanly.
- Rows should avoid splitting across pages when possible.
- Subtotals must be visually distinct from item rows.

## Styling Direction

- Clean, professional, print-friendly layout.
- Conservative color use, likely one accent color derived from branding.
- Font sizes must remain readable; no tiny text.
- Avoid dense borders and visual clutter.

## Currency Presentation

- ARS format: `$ 1.234.567`.
- USD format: `U$S 1.750`.
- Totals are grouped by currency.
- No combined grand total unless a future exchange-rate rule exists.

## Determinism Requirements

- Fixed input must produce stable textual content and predictable structure for tests.
- Rendering logic must avoid embedding volatile timestamps or random identifiers unless they are explicitly injected.

## Reference PDF Learnings

- The business flow is section-first, not line-item-first.
- Conditions and payment terms occupy substantial document space and must be treated as first-class blocks.
- Additional items belong in their own dedicated section.
- The visual layout benefits from strong section separation and compact but readable tables.

## Deferred Design Decisions

- Final brand assets and logos.
- Exact typography based on available Lambda-safe fonts.
- Whether acceptance/signature remains optional in the first release.
