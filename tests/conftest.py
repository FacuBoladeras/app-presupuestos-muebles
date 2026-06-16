import copy
import json
from pathlib import Path

import pytest


@pytest.fixture
def sample_payload():
    payload_path = (
        Path(__file__).parent.parent
        / "services"
        / "quote_pdf_lambda"
        / "sample_payloads"
        / "basic_quote.json"
    )
    return copy.deepcopy(json.loads(payload_path.read_text(encoding="utf-8")))
