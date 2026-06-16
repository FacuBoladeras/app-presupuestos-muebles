import json
from types import SimpleNamespace

from services.quote_pdf_lambda import handler


def _make_event(payload: dict) -> dict:
    return {"body": json.dumps(payload), "isBase64Encoded": False}


def test_lambda_returns_stable_success_shape(sample_payload, monkeypatch):
    monkeypatch.setattr(handler, "BUCKET_NAME", "test-bucket")
    monkeypatch.setattr(handler, "TABLE_NAME", "test-table")
    monkeypatch.setattr(handler, "DOWNLOAD_URL_TTL_SECONDS", 900)

    monkeypatch.setattr(handler, "put_pdf_object", lambda *args, **kwargs: None)
    monkeypatch.setattr(handler, "persist_quote_metadata", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        handler,
        "create_presigned_download_url",
        lambda *args, **kwargs: "https://example.local/presigned",
    )

    response = handler.lambda_handler(
        _make_event(sample_payload),
        SimpleNamespace(aws_request_id="req-123"),
    )

    assert response["statusCode"] == 200
    body = json.loads(response["body"])

    assert body["status"] == "generated"
    assert body["quote_id"].startswith("Q-")
    assert body["pdf_key"].endswith(".pdf")
    assert body["download_url"] == "https://example.local/presigned"
    assert "ARS" in body["totals"]


def test_lambda_returns_validation_error_for_invalid_payload(monkeypatch):
    monkeypatch.setattr(handler, "BUCKET_NAME", "test-bucket")
    monkeypatch.setattr(handler, "TABLE_NAME", "test-table")

    response = handler.lambda_handler(
        _make_event({}),
        SimpleNamespace(aws_request_id="req-456"),
    )

    assert response["statusCode"] == 400
    body = json.loads(response["body"])

    assert body["error"] == "validation_error"
    assert body["message"] == "Invalid quote payload"
    assert isinstance(body["details"], list)


def test_lambda_returns_storage_error_when_persistence_fails(
    sample_payload, monkeypatch
):
    monkeypatch.setattr(handler, "BUCKET_NAME", "test-bucket")
    monkeypatch.setattr(handler, "TABLE_NAME", "test-table")

    def _fail(*args, **kwargs):
        raise RuntimeError("storage down")

    monkeypatch.setattr(handler, "put_pdf_object", _fail)

    response = handler.lambda_handler(
        _make_event(sample_payload),
        SimpleNamespace(aws_request_id="req-789"),
    )

    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["error"] == "storage_error"
    assert body["message"] == "Could not store PDF"
