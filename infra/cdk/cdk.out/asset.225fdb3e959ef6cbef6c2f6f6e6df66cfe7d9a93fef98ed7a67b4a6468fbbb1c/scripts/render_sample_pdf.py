"""Render the anonymized sample quote payload to a local PDF file."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from services.quote_pdf_lambda.local_service import generate_quote_locally


def main() -> None:
    payload_data = json.loads(
        (
            ROOT
            / "services"
            / "quote_pdf_lambda"
            / "sample_payloads"
            / "basic_quote.json"
        ).read_text(encoding="utf-8")
    )
    result = generate_quote_locally(payload_data, output_dir=ROOT / "tmp", sequence=1)
    print(result.output_path)


if __name__ == "__main__":
    main()
