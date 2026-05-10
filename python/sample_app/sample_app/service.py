from __future__ import annotations

from typing import Protocol

PYTHON_MESSAGE = "hello from Python"


class HelloClient(Protocol):
    def hello(self) -> str: ...


class SampleService:
    def __init__(self, cpp_client: HelloClient) -> None:
        self.cpp_client = cpp_client

    def message(self) -> str:
        return f"{PYTHON_MESSAGE}\n{self.cpp_client.hello()}"
