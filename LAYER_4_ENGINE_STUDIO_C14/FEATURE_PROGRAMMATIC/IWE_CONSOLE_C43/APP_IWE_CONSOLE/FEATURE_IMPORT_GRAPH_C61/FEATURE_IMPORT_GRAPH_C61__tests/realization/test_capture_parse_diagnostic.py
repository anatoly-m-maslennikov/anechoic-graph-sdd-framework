from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.\
    FEATURE_IMPORT_GRAPH_C61.SOURCE_CAPTURE.source_parser import _parse  # fmt: skip


def test_python_parse_failure_keeps_diagnostic():
    source = _parse("broken.py", "python", b"def broken(:\n", "stat:test")

    assert source.status == "parse_error"
    assert source.error_message
    assert "broken.py" in source.error_message
