"""Lambda handler for quote PDF generation and persistence."""

from __future__ import annotations

import json
import logging
import os
from datetime import UTC, datetime
from uuid import uuid4

from pydantic import ValidationError

from services.quote_pdf_lambda.models import FullQuoteRequest
from services.quote_pdf_lambda.pdf_renderer import render_quote_pdf
from services.quote_pdf_lambda.pricing import (
    calculate_totals_by_currency,
    format_currency,
)
from services.quote_pdf_lambda.storage import (
    build_pdf_key,
    create_presigned_download_url,
    persist_quote_metadata,
    put_pdf_object,
)


LOGGER = logging.getLogger()
LOGGER.setLevel(os.getenv("LOG_LEVEL", "INFO"))

BUCKET_NAME = os.environ.get("QUOTES_BUCKET_NAME", "")
TABLE_NAME = os.environ.get("QUOTES_TABLE_NAME", "")
S3_PREFIX = os.environ.get("QUOTES_BUCKET_PREFIX", "quotes")
STAGE = os.environ.get("STAGE", "dev")
DOWNLOAD_URL_TTL_SECONDS = int(os.environ.get("DOWNLOAD_URL_TTL_SECONDS", "900"))


def lambda_handler(event: dict, context) -> dict:
    request_id = getattr(context, "aws_request_id", "unknown")
    LOGGER.info("request_started request_id=%s", request_id)

    try:
        payload = _extract_payload(event)
        request = FullQuoteRequest.model_validate(payload)
    except ValidationError as exc:
        LOGGER.warning("validation_failed request_id=%s", request_id)
        return _response(
            400,
            {
                "error": "validation_error",
                "message": "Invalid quote payload",
                "details": exc.errors(),
            },
        )
    except ValueError as exc:
        LOGGER.warning("invalid_request_body request_id=%s", request_id)
        return _response(
            400,
            {
                "error": "validation_error",
                "message": str(exc),
                "details": [],
            },
        )

    quote_id = _generate_quote_id(request.quote.date)

    try:
        totals_raw = calculate_totals_by_currency(request)
        totals_display = {
            currency: format_currency(amount, currency)
            for currency, amount in sorted(totals_raw.items())
        }
        pdf_bytes = render_quote_pdf(request, quote_id=quote_id)
    except Exception:
        LOGGER.exception(
            "pdf_generation_failed request_id=%s quote_id=%s", request_id, quote_id
        )
        return _response(
            500,
            {
                "error": "pdf_generation_error",
                "message": "Could not generate PDF",
            },
        )

    try:
        _ensure_storage_configured()
        pdf_key = build_pdf_key(quote_id, request.quote.date, prefix=S3_PREFIX)
        put_pdf_object(BUCKET_NAME, pdf_key, pdf_bytes)
        persist_quote_metadata(
            TABLE_NAME,
            quote_id=quote_id,
            client_name=request.client.name,
            pdf_key=pdf_key,
            totals=totals_raw,
            created_at=datetime.now(UTC).isoformat(),
            status="generated",
            stage=STAGE,
        )
        download_url = create_presigned_download_url(
            BUCKET_NAME,
            pdf_key,
            expires_seconds=DOWNLOAD_URL_TTL_SECONDS,
        )
    except Exception:
        LOGGER.exception(
            "storage_failed request_id=%s quote_id=%s", request_id, quote_id
        )
        return _response(
            500,
            {
                "error": "storage_error",
                "message": "Could not store PDF",
            },
        )

    LOGGER.info("request_succeeded request_id=%s quote_id=%s", request_id, quote_id)
    return _response(
        200,
        {
            "quote_id": quote_id,
            "status": "generated",
            "pdf_key": pdf_key,
            "download_url": download_url,
            "totals": totals_display,
        },
    )


def _extract_payload(event: dict) -> dict:
    body = event.get("body")
    if body is None:
        raise ValueError("Missing request body")

    if event.get("isBase64Encoded"):
        raise ValueError("Base64 encoded payload is not supported")

    if isinstance(body, str):
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise ValueError("Request body must be valid JSON") from exc
    if isinstance(body, dict):
        return body

    raise ValueError("Unsupported request body type")


def _generate_quote_id(quote_date) -> str:
    return f"Q-{quote_date.year}-{uuid4().hex[:6].upper()}"


def _ensure_storage_configured() -> None:
    if not BUCKET_NAME or not TABLE_NAME:
        raise RuntimeError("Missing storage configuration")


def _response(status_code: int, payload: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "content-type,authorization,x-api-key",
            "Access-Control-Allow-Methods": "POST,OPTIONS",
        },
        "body": json.dumps(payload, ensure_ascii=False),
    }
