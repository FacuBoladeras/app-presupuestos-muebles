"""Pure pricing calculations for quote totals."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from services.quote_pdf_lambda.models import (
    AdditionalItem,
    Currency,
    FullQuoteRequest,
    QuoteSection,
)


Totals = dict[Currency, Decimal]


def format_currency(amount: Decimal | int | float | str, currency: Currency) -> str:
    value = Decimal(str(amount)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    formatted = f"{int(value):,}".replace(",", ".")

    if currency == "ARS":
        return f"$ {formatted}"
    if currency == "USD":
        return f"U$S {formatted}"

    raise ValueError(f"Unsupported currency: {currency}")


def calculate_section_total(section: QuoteSection) -> tuple[Currency, Decimal] | None:
    """Return the commercial total for one section.

    Slice 1 policy:
    - If the section declares an explicit subtotal, that value is authoritative.
    - Otherwise total priced items.
    - Descriptive rows without prices are ignored.
    """

    if section.subtotal_amount is not None:
        return section.currency, section.subtotal_amount  # type: ignore[return-value]

    totals: dict[Currency, Decimal] = defaultdict(Decimal)
    for item in section.items:
        if item.unit_price is None:
            continue
        totals[item.currency] += item.unit_price * item.quantity  # type: ignore[index]

    if not totals:
        return None
    if len(totals) > 1:
        raise ValueError(
            "A section without explicit subtotal cannot contain priced items in multiple currencies"
        )

    currency, amount = next(iter(totals.items()))
    return currency, amount


def calculate_additional_total(items: list[AdditionalItem]) -> Totals:
    totals: dict[Currency, Decimal] = defaultdict(Decimal)
    for item in items:
        totals[item.currency] += item.amount
    return dict(totals)


def calculate_totals_by_currency(request: FullQuoteRequest) -> Totals:
    totals: dict[Currency, Decimal] = defaultdict(Decimal)

    for section in request.sections:
        section_total = calculate_section_total(section)
        if section_total is None:
            continue
        currency, amount = section_total
        totals[currency] += amount

    for currency, amount in calculate_additional_total(
        request.additional_items
    ).items():
        totals[currency] += amount

    return dict(totals)
