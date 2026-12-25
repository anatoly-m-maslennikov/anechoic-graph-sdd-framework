"""C201 startup phase records. The host owns log routing and retention."""

import logging
import sys
from contextlib import contextmanager, suppress
from datetime import UTC, datetime
from time import monotonic_ns

LOGGER = logging.getLogger("anechoic.studio.C201.startup")


def _emit(code, outcome, correlation_id, scope, elapsed_ns=None):
    failed = outcome == "failed"
    fields = {
        "timestamp": datetime.now(UTC)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z"),
        "component": "C201",
        "event": "runtime_startup",
        "code": f"C201.startup.{code}",
        "operation": code,
        "outcome": outcome,
        "severity": "ERROR" if failed else "INFO",
        "correlation_id": correlation_id,
        **scope,
    }
    if elapsed_ns is not None:
        fields["elapsed_ms"] = elapsed_ns / 1_000_000
    if failed:
        fields["reason"] = "startup step did not confirm success"
        fields["disposition"] = "startup_aborted_no_replay"
    try:
        LOGGER.log(
            logging.ERROR if failed else logging.INFO,
            "C201 startup step",
            extra=fields,
        )
    except Exception:  # noqa: BLE001 - a host-supplied handler must not replace startup's outcome.
        with suppress(Exception):
            print("C201 startup diagnostic emission failed", file=sys.stderr)


@contextmanager
def startup_step(
    code, correlation_id, *, project_prefix=None, project_ordinal=None
):
    scope = (
        {"project_binding": "unbound"}
        if project_prefix is None
        else {
            "project_prefix": project_prefix[:64],
            "project_ordinal": project_ordinal,
        }
    )
    start = monotonic_ns()
    _emit(code, "started", correlation_id, scope)
    try:
        yield
    except BaseException:
        _emit(code, "failed", correlation_id, scope, monotonic_ns() - start)
        raise
    else:
        _emit(code, "done", correlation_id, scope, monotonic_ns() - start)
