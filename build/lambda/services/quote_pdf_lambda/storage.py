"""AWS storage helpers for quote PDF persistence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import boto3


def build_pdf_key(quote_id: str, quote_date: date, prefix: str = "quotes") -> str:
    return f"{prefix}/{quote_date:%Y}/{quote_date:%m}/{quote_id}.pdf"


def put_pdf_object(bucket_name: str, object_key: str, pdf_bytes: bytes) -> None:
    s3_client = boto3.client("s3")
    s3_client.put_object(
        Bucket=bucket_name,
        Key=object_key,
        Body=pdf_bytes,
        ContentType="application/pdf",
        ServerSideEncryption="AES256",
    )


def create_presigned_download_url(
    bucket_name: str,
    object_key: str,
    expires_seconds: int = 900,
) -> str:
    s3_client = boto3.client("s3")
    return s3_client.generate_presigned_url(
        ClientMethod="get_object",
        Params={"Bucket": bucket_name, "Key": object_key},
        ExpiresIn=expires_seconds,
    )


def persist_quote_metadata(
    table_name: str,
    *,
    quote_id: str,
    client_name: str,
    pdf_key: str,
    totals: dict[str, Decimal],
    created_at: str,
    status: str = "generated",
    stage: str = "dev",
) -> None:
    table = boto3.resource("dynamodb").Table(table_name)
    table.put_item(
        Item={
            "quote_id": quote_id,
            "created_at": created_at,
            "status": status,
            "client_name": client_name,
            "pdf_key": pdf_key,
            "totals": {currency: str(amount) for currency, amount in totals.items()},
            "stage": stage,
        }
    )
