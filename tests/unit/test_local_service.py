from decimal import Decimal

from services.quote_pdf_lambda.local_service import (
    build_rudimentary_payload,
    generate_quote_id,
    generate_quote_locally,
    generate_rudimentary_quote_locally,
)


def test_generate_quote_id_uses_year_and_sequence():
    from datetime import date

    assert generate_quote_id(date(2026, 5, 13), sequence=7) == "Q-2026-000007"


def test_generate_quote_locally_writes_pdf(sample_payload, tmp_path):
    result = generate_quote_locally(sample_payload, output_dir=tmp_path, sequence=3)

    assert result.quote_id == "Q-2026-000003"
    assert result.output_path.exists()
    assert result.output_path.name == "Q-2026-000003.pdf"
    assert result.pdf_bytes.startswith(b"%PDF")
    assert result.totals_display["ARS"] == "$ 381.200"


def test_build_rudimentary_payload_fills_required_minimums(sample_payload):
    sample_payload["client"]["name"] = ""
    sample_payload["business"]["name"] = ""
    sample_payload["technical_description"] = []
    sample_payload["components"] = []
    sample_payload["final_price"] = {}

    payload = build_rudimentary_payload(sample_payload)

    assert payload["client"]["name"] == "Cliente sin definir"
    assert payload["business"]["name"] == "Empresa sin definir"
    assert payload["technical_description"] == ["Descripción técnica preliminar."]
    assert (
        payload["components"][0]["description"]
        == "Componente preliminar para borrador."
    )
    assert payload["final_price"]["amount"] == Decimal("0")


def test_generate_rudimentary_quote_locally_handles_incomplete_payload(
    sample_payload, tmp_path
):
    sample_payload["client"]["name"] = ""
    sample_payload["technical_description"] = []
    sample_payload["components"] = []

    result = generate_rudimentary_quote_locally(
        sample_payload, output_dir=tmp_path, sequence=9
    )

    assert result.quote_id == "Q-2026-000009"
    assert result.output_path.exists()
    assert result.payload.client.name == "Cliente sin definir"
    assert (
        result.payload.components[0].description
        == "Componente preliminar para borrador."
    )


def test_build_rudimentary_payload_supports_decimal_values(sample_payload):
    sample_payload["final_price"]["amount"] = Decimal("350000")
    sample_payload["additional_items"][0]["amount"] = Decimal("15000")

    payload = build_rudimentary_payload(sample_payload)

    assert payload["final_price"]["amount"] == Decimal("350000")
    assert payload["additional_items"][0]["amount"] == Decimal("15000")
