from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from sample_app.cpp_client import CppHelloClient


def write_executable(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    path.chmod(0o755)
    return path


def test_cpp_client_captures_stdout(tmp_path: Path) -> None:
    executable = write_executable(
        tmp_path / "hello.sh",
        "#!/usr/bin/env sh\nprintf 'hello from C++\\n'\n",
    )

    assert CppHelloClient(executable).hello() == "hello from C++"


def test_cpp_client_raises_when_executable_fails(tmp_path: Path) -> None:
    executable = write_executable(
        tmp_path / "fail.sh",
        "#!/usr/bin/env sh\nprintf 'bad news\\n'\nexit 7\n",
    )

    with pytest.raises(subprocess.CalledProcessError):
        CppHelloClient(executable).hello()
