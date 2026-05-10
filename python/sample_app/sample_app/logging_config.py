from __future__ import annotations

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    # Keep logging configuration deliberately small and standard-library-only.
    # Container platforms capture stdout/stderr by default, so stderr is the
    # right place for diagnostics and lifecycle events.
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        # Plain text is enough for this reference app. The event name is the
        # message, so logs stay easy to grep in Docker, GitHub Actions, or a
        # copied terminal transcript.
        format="%(levelname)s %(name)s %(message)s",
        stream=sys.stderr,
        # force=True makes repeated CLI calls in tests deterministic by replacing
        # any previous basicConfig handlers.
        force=True,
    )
