from __future__ import annotations

from pathlib import Path

from sample_app.cli import main


def write_executable(path: Path) -> Path:
    path.write_text("#!/usr/bin/env sh\nprintf 'hello from C++\\n'\n", encoding="utf-8")
    path.chmod(0o755)
    return path


def test_cli_run_option_prints_python_and_cpp_messages(tmp_path: Path, capsys) -> None:
    executable = write_executable(tmp_path / "hello.sh")

    assert main(["--run", str(executable)]) == 0

    captured = capsys.readouterr()
    assert captured.out.strip().splitlines() == ["hello from Python", "hello from C++"]
    assert "service_starting" in captured.err
    assert "cpp_process_starting" in captured.err
    assert "cpp_process_completed" in captured.err
    assert "service_completed" in captured.err
