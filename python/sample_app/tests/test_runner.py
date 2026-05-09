from sample_app.runner import PYTHON_MESSAGE, format_message


def test_format_message_includes_python_and_cpp_messages() -> None:
    assert format_message("hello from C++") == f"{PYTHON_MESSAGE}\nhello from C++"
