"""Build a Linux-compatible Lambda deployment package locally.

This script downloads manylinux wheels for Python 3.12 and stages the
`services/` package so CDK can package from `build/lambda/` without Docker.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build" / "lambda"
REQUIREMENTS = ROOT / "services" / "quote_pdf_lambda" / "requirements-lambda.txt"
SERVICES_DIR = ROOT / "services"


def main() -> None:
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "--platform",
        "manylinux2014_x86_64",
        "--implementation",
        "cp",
        "--python-version",
        "3.12",
        "--only-binary=:all:",
        "--target",
        str(BUILD_DIR),
        "-r",
        str(REQUIREMENTS),
    ]
    subprocess.run(cmd, check=True)

    shutil.copytree(SERVICES_DIR, BUILD_DIR / "services", dirs_exist_ok=True)
    print(BUILD_DIR)


if __name__ == "__main__":
    main()
