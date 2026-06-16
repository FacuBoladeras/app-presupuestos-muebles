from decimal import Decimal

from services.quote_pdf_lambda.models import FullQuoteRequest
from services.quote_pdf_lambda.pricing import calculate_totals_by_currency


def test_totals_start_from_final_price(sample_payload):
    payload = FullQuoteRequest.model_validate(sample_payload)

    totals = calculate_totals_by_currency(payload)

    assert totals["ARS"] == Decimal("381200")
    assert "USD" not in totals


def test_totals_support_mixed_currency_additionals(sample_payload):
    sample_payload["additional_items"].append(
        {"description": "Accesorio importado", "amount": 100, "currency": "USD"}
    )

    payload = FullQuoteRequest.model_validate(sample_payload)

    totals = calculate_totals_by_currency(payload)

    assert totals["ARS"] == Decimal("381200")
    assert totals["USD"] == Decimal("100")
