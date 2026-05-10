from sample_app.service import PYTHON_MESSAGE, SampleService


class FakeCppClient:
    def hello(self) -> str:
        return "hello from C++"


def test_service_combines_python_and_cpp_messages() -> None:
    service = SampleService(FakeCppClient())

    assert service.message() == f"{PYTHON_MESSAGE}\nhello from C++"
