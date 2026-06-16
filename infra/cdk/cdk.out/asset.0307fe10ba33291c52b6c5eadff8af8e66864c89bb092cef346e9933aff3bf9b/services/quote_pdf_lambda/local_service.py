"""Local workflow helpers for validating input and generating quote PDFs."""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from services.quote_pdf_lambda.models import Currency, FullQuoteRequest
from services.quote_pdf_lambda.pdf_renderer import render_quote_pdf
from services.quote_pdf_lambda.pricing import (
    calculate_totals_by_currency,
    format_currency,
)


ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_PAYLOAD_PATH = (
    ROOT_DIR / "services" / "quote_pdf_lambda" / "sample_payloads" / "basic_quote.json"
)
DEFAULT_OUTPUT_DIR = ROOT_DIR / "tmp" / "generated_quotes"


@dataclass(slots=True)
class LocalQuoteResult:
    quote_id: str
    payload: FullQuoteRequest
    totals_raw: dict[Currency, Decimal]
    totals_display: dict[Currency, str]
    pdf_bytes: bytes
    output_path: Path


def load_sample_payload() -> dict[str, Any]:
    return json.loads(SAMPLE_PAYLOAD_PATH.read_text(encoding="utf-8"))


def generate_quote_id(quote_date: date, sequence: int = 1) -> str:
    return f"Q-{quote_date.year}-{sequence:06d}"


def prepare_quote_preview(
    payload_data: dict[str, Any],
) -> tuple[FullQuoteRequest, dict[Currency, str]]:
    payload = FullQuoteRequest.model_validate(payload_data)
    totals_raw = calculate_totals_by_currency(payload)
    totals_display: dict[Currency, str] = {
        currency: format_currency(amount, currency)
        for currency, amount in sorted(totals_raw.items())
    }
    return payload, totals_display


def build_rudimentary_payload(payload_data: dict[str, Any]) -> dict[str, Any]:
    draft = copy.deepcopy(payload_data)

    client = draft.setdefault("client", {})
    client["name"] = (client.get("name") or "Cliente sin definir").strip()
    client.setdefault("phone", "")
    client.setdefault("email", "")
    client.setdefault("address", "")

    quote = draft.setdefault("quote", {})
    quote.setdefault("date", date.today().isoformat())
    quote.setdefault("valid_until", quote["date"])
    quote.setdefault("currency_default", "ARS")
    quote.setdefault("notes", "")

    business = draft.setdefault("business", {})
    business["name"] = (business.get("name") or "Empresa sin definir").strip()
    business.setdefault("slogan", "")
    business.setdefault("city", "")
    business.setdefault("logo_key", None)

    technical_description = [
        line for line in draft.get("technical_description", []) if str(line).strip()
    ]
    if not technical_description:
        technical_description = ["Descripción técnica preliminar."]
    draft["technical_description"] = technical_description

    sections = draft.get("sections", [])
    sanitized_sections: list[dict[str, Any]] = []
    for index, section in enumerate(sections, start=1):
        title = str(section.get("title") or "").strip() or f"Sección {index}"
        raw_items = section.get("items", [])
        sanitized_items = []

        for item in raw_items:
            if not any(
                str(value).strip() not in {"", "None", "nan"} for value in item.values()
            ):
                continue
            quantity = int(item.get("quantity") or 1)
            unit_price = item.get("unit_price")
            currency = item.get("currency") or None
            if unit_price not in (None, "", "None") and currency is None:
                currency = quote["currency_default"]
            sanitized_items.append(
                {
                    "code": item.get("code") or "GEN",
                    "quantity": max(quantity, 1),
                    "description": (
                        item.get("description") or "Ítem preliminar"
                    ).strip(),
                    "unit_price": unit_price,
                    "currency": currency,
                    "notes": item.get("notes") or "",
                }
            )

        if not sanitized_items:
            sanitized_items = [
                {
                    "code": "GEN",
                    "quantity": 1,
                    "description": "Ítem preliminar para borrador.",
                    "unit_price": None,
                    "currency": None,
                    "notes": "",
                }
            ]

        sanitized_sections.append(
            {
                "title": title,
                "description": section.get("description") or "",
                "items": sanitized_items,
                "subtotal_label": section.get("subtotal_label") or "",
                "subtotal_amount": section.get("subtotal_amount"),
                "currency": section.get("currency"),
            }
        )

    if not sanitized_sections:
        sanitized_sections = [
            {
                "title": "Sección preliminar",
                "description": "Borrador generado para revisión local.",
                "items": [
                    {
                        "code": "GEN",
                        "quantity": 1,
                        "description": "Ítem preliminar para borrador.",
                        "unit_price": None,
                        "currency": None,
                        "notes": "",
                    }
                ],
                "subtotal_label": "",
                "subtotal_amount": None,
                "currency": None,
            }
        ]

    draft["sections"] = sanitized_sections
    draft["additional_items"] = [
        item for item in draft.get("additional_items", []) if item.get("description")
    ]
    draft["payment_terms"] = [
        line for line in draft.get("payment_terms", []) if str(line).strip()
    ]
    draft["commercial_terms"] = [
        line for line in draft.get("commercial_terms", []) if str(line).strip()
    ]
    draft["delivery_conditions"] = [
        line for line in draft.get("delivery_conditions", []) if str(line).strip()
    ]
    draft["installation_conditions"] = [
        line for line in draft.get("installation_conditions", []) if str(line).strip()
    ]
    draft["project_summary"] = (
        draft.get("project_summary") or "Borrador preliminar para revisión local."
    )

    return draft


def generate_quote_locally(
    payload_data: dict[str, Any],
    output_dir: str | Path | None = None,
    sequence: int = 1,
) -> LocalQuoteResult:
    payload, totals_display = prepare_quote_preview(payload_data)
    totals_raw = calculate_totals_by_currency(payload)
    quote_id = generate_quote_id(payload.quote.date, sequence)
    pdf_bytes = render_quote_pdf(payload, quote_id=quote_id)

    base_output_dir = Path(output_dir) if output_dir is not None else DEFAULT_OUTPUT_DIR
    base_output_dir.mkdir(parents=True, exist_ok=True)
    output_path = base_output_dir / f"{quote_id}.pdf"
    output_path.write_bytes(pdf_bytes)

    return LocalQuoteResult(
        quote_id=quote_id,
        payload=payload,
        totals_raw=totals_raw,
        totals_display=totals_display,
        pdf_bytes=pdf_bytes,
        output_path=output_path,
    )


def generate_rudimentary_quote_locally(
    payload_data: dict[str, Any],
    output_dir: str | Path | None = None,
    sequence: int = 1,
) -> LocalQuoteResult:
    return generate_quote_locally(
        build_rudimentary_payload(payload_data),
        output_dir=output_dir,
        sequence=sequence,
    )
