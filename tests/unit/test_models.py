import pytest
from pydantic import ValidationError

from services.quote_pdf_lambda.models import FullQuoteRequest


def test_sample_payload_validates(sample_payload):
    payload = FullQuoteRequest.model_validate(sample_payload)

    assert payload.client.name == "Cliente Ejemplo"
    assert payload.furniture_name == "Escritorio gamer a medida"


def test_final_price_currency_is_required(sample_payload):
    sample_payload["final_price"]["currency"] = None

    with pytest.raises(ValidationError):
        FullQuoteRequest.model_validate(sample_payload)


def test_valid_until_cannot_precede_quote_date(sample_payload):
    sample_payload["quote"]["valid_until"] = "2026-05-01"

    with pytest.raises(ValidationError):
        FullQuoteRequest.model_validate(sample_payload)
