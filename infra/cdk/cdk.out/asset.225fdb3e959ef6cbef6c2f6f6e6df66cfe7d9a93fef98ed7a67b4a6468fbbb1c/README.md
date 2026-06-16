# Melamina Budget PDF App

MVP para generar presupuestos PDF profesionales de amoblamientos a medida.

## Estado actual

- Planeamiento SDD inicial completado.
- Slice 1 local implementado.
- Slice 2/3 base implementados en código (`handler.py` + `storage.py`).
- Validación de payload con Pydantic.
- Cálculo de totales por moneda.
- Render PDF local con ReportLab.
- Flujo local listo para Streamlit sin Lambda.
- Suite unitaria verificada: `13 passed` el 2026-06-12.
- Infra CDK creada en `infra/cdk/` y validada con `cdk synth` + `cdk diff` (sin deploy).

## Estructura relevante

```text
docs/
memory/
services/quote_pdf_lambda/
tests/unit/
scripts/render_sample_pdf.py
app/streamlit_app/main.py
```

## Render local de muestra

```bash
python scripts/render_sample_pdf.py
```

Genera `tmp/Q-2026-000001.pdf` usando `services/quote_pdf_lambda/sample_payloads/basic_quote.json`.

El flujo normal desde Streamlit usa por defecto `tmp/generated_quotes/`.

## Streamlit local

```bash
streamlit run app/streamlit_app/main.py
```

La app permite editar el payload, validar en vivo, previsualizar el JSON y exportar el PDF localmente.

Si el payload todavía está incompleto, la UI ahora ofrece `Generar borrador rudimentario` para forzar un PDF preliminar con placeholders mínimos y así poder iterar el layout antes de cerrar todos los datos.

Además, la UI ahora muestra un resumen comercial del borrador, métricas rápidas del estado actual y editores de tablas más amigables para sectores y adicionales.

## Tests unitarios

```bash
python -m pytest tests/unit
```

## Próximo slice

- ejecutar bootstrap CDK con aprobación humana
- deploy de stack dev
- pruebas end-to-end API Gateway -> Lambda -> S3 -> DynamoDB
- endurecimiento pendiente: auth API y política de retención S3
