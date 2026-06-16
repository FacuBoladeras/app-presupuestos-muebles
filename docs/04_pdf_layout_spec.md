# PDF Layout Specification

## Objective

Generate a professional budget PDF aligned with the single-furniture commercial template.

## Keep As-Is (confirmed)

- Header block (business identity + quote metadata).
- Client block.
- Footer with page numbering.

## Redesign Focus

The product-delivery block must follow this structure:

1. **Detalle del amoblamiento**
   - Furniture name
   - Optional furniture description
   - Optional dimensions list
2. **Componentes** table
   - Columns: code, quantity, description
3. **Precio final** block
   - One explicit commercial amount for the furniture
4. **Adicionales** (if any)
5. **Totales por moneda**

## Remaining Blocks

- Technical description
- Payment terms
- Important conditions
- Acceptance/signature block

## Currency Rules

- ARS format: `$ 1.234.567`
- USD format: `U$S 1.750`
- No automatic cross-currency conversion

## Determinism

- With fixed payload input, generated textual content and structure must stay stable for tests.
