import logging

import pytest
from sample_app.service import PYTHON_MESSAGE, SampleService


class FakeCppClient:
    def hello(self) -> str:
        return "hello from C++"


class FailingCppClient:
    def hello(self) -> str:
        raise RuntimeError("boom")


def test_service_combines_python_and_cpp_messages(caplog: pytest.LogCaptureFixture) -> None:
    service = SampleService(FakeCppClient())

    with caplog.at_level(logging.INFO):
        assert service.message() == f"{PYTHON_MESSAGE}\nhello from C++"

    assert "service_starting" in caplog.messages
    assert "service_completed" in caplog.messages


def test_service_logs_failure(caplog: pytest.LogCaptureFixture) -> None:
    service = SampleService(FailingCppClient())

    with caplog.at_level(logging.INFO), pytest.raises(RuntimeError, match="boom"):
        service.message()

    assert "service_starting" in caplog.messages
    assert "service_failed" in caplog.messages
