from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sample_app.cpp_client import CppHelloClient
from sample_app.logging_config import configure_logging
from sample_app.service import SampleService


def main(argv: list[str] | None = None) -> int:
    # Keep all command-line parsing in this module. That leaves the service layer
    # easy to unit test because tests can construct it directly without having to
    # fake argv or argparse behavior.
    parser = argparse.ArgumentParser(description="Run the sample Python app.")
    parser.add_argument(
        "--run",
        type=Path,
        required=True,
        # The Python controller receives the path to the C++ program instead of
        # discovering it globally. This keeps the sample explicit and avoids
        # hidden assumptions about install locations or the current shell PATH.
        help="Path to the built C++ hello_world executable.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Python logging level.",
    )
    args = parser.parse_args(argv)

    # Configure logging at the process boundary. Library-style modules below
    # create loggers, but they do not decide where logs go; the CLI does that
    # once, before the service starts doing work.
    configure_logging(args.log_level)

    # Wire the tiny application graph by hand. This is intentionally boring:
    # CLI -> service -> C++ client. A larger app might use more factories or
    # dependency injection, but that would obscure the skeleton this repo is
    # meant to demonstrate.
    service = SampleService(CppHelloClient(args.run))

    # This line is the user-visible application output, so it stays on stdout.
    # Diagnostic lifecycle events go through logging_config.py and land on
    # stderr, which Docker and GitHub Actions also capture cleanly.
    sys.stdout.write(service.message() + "\n")
    return 0
