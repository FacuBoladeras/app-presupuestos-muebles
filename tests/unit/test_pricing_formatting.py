from decimal import Decimal

from services.quote_pdf_lambda.pricing import format_currency


def test_format_currency_ars_uses_local_separator():
    assert format_currency(Decimal("1234567"), "ARS") == "$ 1.234.567"


def test_format_currency_usd_uses_business_prefix():
    assert format_currency(Decimal("1750"), "USD") == "U$S 1.750"
