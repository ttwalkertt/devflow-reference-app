from __future__ import annotations

import subprocess
from pathlib import Path


class CppHelloClient:
    def __init__(self, executable: Path) -> None:
        self.executable = executable

    def hello(self) -> str:
        completed = subprocess.run(
            [str(self.executable)],
            check=True,
            text=True,
            capture_output=True,
        )
        return completed.stdout.strip()
