from __future__ import annotations

import logging
import subprocess
from pathlib import Path

import pytest
from sample_app.cpp_client import CppHelloClient


def write_executable(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    path.chmod(0o755)
    return path


def test_cpp_client_captures_stdout(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    executable = write_executable(
        tmp_path / "hello.sh",
        "#!/usr/bin/env sh\nprintf 'hello from C++\\n'\n",
    )

    with caplog.at_level(logging.INFO):
        assert CppHelloClient(executable).hello() == "hello from C++"

    assert "cpp_process_starting" in caplog.messages
    assert "cpp_process_completed" in caplog.messages


def test_cpp_client_logs_stderr_warning(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    executable = write_executable(
        tmp_path / "stderr.sh",
        "#!/usr/bin/env sh\nprintf 'hello from C++\\n'\nprintf 'heads up\\n' >&2\n",
    )

    with caplog.at_level(logging.INFO):
        assert CppHelloClient(executable).hello() == "hello from C++"

    assert "cpp_process_stderr heads up" in caplog.messages
    assert "cpp_process_completed" in caplog.messages


def test_cpp_client_raises_when_executable_fails(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    executable = write_executable(
        tmp_path / "fail.sh",
        "#!/usr/bin/env sh\nprintf 'bad news\\n' >&2\nexit 7\n",
    )

    with caplog.at_level(logging.INFO), pytest.raises(subprocess.CalledProcessError):
        CppHelloClient(executable).hello()

    assert "cpp_process_stderr bad news" in caplog.messages
    assert "cpp_process_failed" in caplog.messages
