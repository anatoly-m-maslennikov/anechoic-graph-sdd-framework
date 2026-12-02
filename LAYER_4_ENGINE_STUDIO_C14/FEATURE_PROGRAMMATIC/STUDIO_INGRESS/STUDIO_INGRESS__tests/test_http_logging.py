import json
import logging

from FEATURE_PROGRAMMATIC.runtime_contracts.http_logging import (
    SafeHttpFormatter,
)


def test_http_diagnostics_do_not_include_request_or_exception_text():
    record = logging.LogRecord(
        "uvicorn.error",
        logging.ERROR,
        __file__,
        1,
        "private-project-path %s",
        ("secret",),
        None,
        "serve",
    )
    data = json.loads(SafeHttpFormatter("STUDIO_INGRESS").format(record))
    assert data["event"] == "http_server_serve"
    assert data["outcome"] == "failed"
    assert "private-project-path" not in str(data)
    assert "secret" not in str(data)
