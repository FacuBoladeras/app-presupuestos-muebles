from services.quote_pdf_lambda.models import FullQuoteRequest
from services.quote_pdf_lambda.pdf_renderer import render_quote_pdf


def test_pdf_renderer_returns_non_empty_pdf_bytes(sample_payload):
    payload = FullQuoteRequest.model_validate(sample_payload)

    pdf_bytes = render_quote_pdf(payload, quote_id="Q-2026-000001")

    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 2000
