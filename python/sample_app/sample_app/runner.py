from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

PYTHON_MESSAGE = "hello from Python"


def format_message(cpp_message: str) -> str:
    return f"{PYTHON_MESSAGE}\n{cpp_message}"


def run_cpp_hello(executable: Path) -> str:
    completed = subprocess.run(
        [str(executable)],
        check=True,
        text=True,
        capture_output=True,
    )
    return completed.stdout.strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the sample Python app.")
    parser.add_argument(
        "--cpp-exe",
        type=Path,
        required=True,
        help="Path to the built C++ hello_world executable.",
    )
    args = parser.parse_args(argv)

    print(format_message(run_cpp_hello(args.cpp_exe)))
    return 0
