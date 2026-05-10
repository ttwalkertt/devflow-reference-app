from __future__ import annotations

import logging
import subprocess
from pathlib import Path

LOGGER = logging.getLogger(__name__)


class CppHelloClient:
    # This class is the single boundary between Python and the external C++
    # executable. Keeping subprocess interaction here prevents command execution
    # details from leaking into the CLI or business/service layer.
    def __init__(self, executable: Path) -> None:
        # Store paths as pathlib.Path so callers can pass concrete filesystem
        # values around without converting to strings until subprocess needs one.
        self.executable = executable

    def hello(self) -> str:
        # Emit a lifecycle log before launching the child process. In a container
        # runtime this goes to stderr/stdout collection instead of a file inside
        # the image or container filesystem.
        LOGGER.info("cpp_process_starting", extra={"cpp_executable": str(self.executable)})
        try:
            # capture_output=True is important here. The C++ program's stdout and
            # stderr become data controlled by the Python service instead of
            # uncontrolled child-process output mixed into the parent stream.
            completed = subprocess.run(
                [str(self.executable)],
                check=True,
                text=True,
                capture_output=True,
            )
        except subprocess.CalledProcessError as exc:
            # If the C++ program writes stderr before failing, surface it through
            # Python logging. The service can then fail normally while logs still
            # contain the useful child-process diagnostic.
            if exc.stderr:
                LOGGER.error("cpp_process_stderr %s", exc.stderr.strip())
            LOGGER.error(
                "cpp_process_failed",
                extra={
                    "cpp_executable": str(self.executable),
                    "returncode": exc.returncode,
                },
            )
            raise

        # A successful process can still write stderr. Treat that as a warning
        # because the call succeeded, but the child process is telling us
        # something noteworthy happened.
        if completed.stderr:
            LOGGER.warning("cpp_process_stderr %s", completed.stderr.strip())

        # Keep the completion event separate from the returned value. Logs are
        # diagnostics; the returned stdout is the intentional application data.
        LOGGER.info(
            "cpp_process_completed",
            extra={
                "cpp_executable": str(self.executable),
                "returncode": completed.returncode,
            },
        )

        # The C++ executable currently prints one line. strip() preserves the old
        # application behavior by removing the trailing newline from that stdout.
        return completed.stdout.strip()
