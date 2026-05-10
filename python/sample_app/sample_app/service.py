from __future__ import annotations

import logging
from typing import Protocol

PYTHON_MESSAGE = "hello from Python"
LOGGER = logging.getLogger(__name__)


class HelloClient(Protocol):
    # A Protocol documents the tiny interface the service needs from the C++
    # boundary. Tests can provide a fake object with hello() and avoid running a
    # real subprocess.
    def hello(self) -> str: ...


class SampleService:
    # The service owns orchestration, not CLI parsing and not subprocess details.
    # That separation is the main "service-shaped" lesson in this sample.
    def __init__(self, cpp_client: HelloClient) -> None:
        self.cpp_client = cpp_client

    def message(self) -> str:
        # Lifecycle logs give container runtimes and CI systems enough context to
        # show what the controller was doing around the external C++ call.
        LOGGER.info("service_starting")
        try:
            # The service combines Python-owned behavior with the result from the
            # C++ boundary. It returns a string so the caller can decide whether
            # to print it, test it, or send it somewhere else later.
            message = f"{PYTHON_MESSAGE}\n{self.cpp_client.hello()}"
        except Exception:
            # Log with exception details, then re-raise. The CLI/CI should still
            # see a real failure rather than a swallowed error.
            LOGGER.exception("service_failed")
            raise
        LOGGER.info("service_completed")
        return message
