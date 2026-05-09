from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]

pytestmark = pytest.mark.integration


def build_cpp_hello(build_dir: Path) -> Path:
    subprocess.run(
        ["cmake", "-S", str(REPO_ROOT / "cpp"), "-B", str(build_dir), "-G", "Ninja"],
        check=True,
    )
    subprocess.run(["cmake", "--build", str(build_dir), "--target", "hello_world"], check=True)
    executable = build_dir / "hello_world"
    assert executable.exists()
    return executable


def test_cpp_hello_world_output(tmp_path: Path) -> None:
    configured_executable = os.environ.get("CPP_HELLO_EXE")
    executable = (
        Path(configured_executable) if configured_executable else build_cpp_hello(tmp_path / "cpp")
    )

    completed = subprocess.run(
        [str(executable)],
        check=True,
        text=True,
        capture_output=True,
    )

    assert completed.stdout.strip() == "hello from C++"


def test_python_app_runs_cpp_hello(tmp_path: Path) -> None:
    configured_executable = os.environ.get("CPP_HELLO_EXE")
    executable = (
        Path(configured_executable) if configured_executable else build_cpp_hello(tmp_path / "cpp")
    )

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "sample_app",
            "--cpp-exe",
            str(executable),
        ],
        cwd=REPO_ROOT,
        env={**os.environ, "PYTHONPATH": str(REPO_ROOT / "python" / "sample_app")},
        check=True,
        text=True,
        capture_output=True,
    )

    assert completed.stdout.strip().splitlines() == ["hello from Python", "hello from C++"]
