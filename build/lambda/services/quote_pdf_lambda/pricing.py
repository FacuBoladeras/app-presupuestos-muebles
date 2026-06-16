"""Pure pricing calculations for quote totals."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from services.quote_pdf_lambda.models import AdditionalItem, Currency, FullQuoteRequest


Totals = dict[Currency, Decimal]


def format_currency(amount: Decimal | int | float | str, currency: Currency) -> str:
    value = Decimal(str(amount)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    formatted = f"{int(value):,}".replace(",", ".")

    if currency == "ARS":
        return f"$ {formatted}"
    if currency == "USD":
        return f"U$S {formatted}"

    raise ValueError(f"Unsupported currency: {currency}")


def calculate_additional_total(items: list[AdditionalItem]) -> Totals:
    totals: dict[Currency, Decimal] = defaultdict(Decimal)
    for item in items:
        totals[item.currency] += item.amount
    return dict(totals)


def calculate_totals_by_currency(request: FullQuoteRequest) -> Totals:
    totals: dict[Currency, Decimal] = defaultdict(Decimal)

    totals[request.final_price.currency] += request.final_price.amount

    for currency, amount in calculate_additional_total(
        request.additional_items
    ).items():
        totals[currency] += amount

    return dict(totals)
