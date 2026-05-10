from __future__ import annotations

import argparse
from pathlib import Path

from sample_app.cpp_client import CppHelloClient
from sample_app.service import SampleService


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the sample Python app.")
    parser.add_argument(
        "--run",
        type=Path,
        required=True,
        help="Path to the built C++ hello_world executable.",
    )
    args = parser.parse_args(argv)

    service = SampleService(CppHelloClient(args.run))
    print(service.message())
    return 0
