"""Run legacy Atom lifecycle workers from the Backend."""

from contextlib import closing
import sys

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
    LIFECYCLE_WORKER,
)


def _worker_outcome(request, records):
    with closing(
        JsonLineClient(LIFECYCLE_WORKER, "--json-lines", name="Atom Lifecycle")
    ) as client:
        response = client.request(request, records=records)
    if isinstance(response, dict) and isinstance(response.get("error"), str):
        raise RuntimeError(response["error"])
    result = response.get("result") if isinstance(response, dict) else None
    if (
        not isinstance(result, dict)
        or not isinstance(result.get("outcome"), str)
        or not isinstance(result.get("effects"), list)
        or not isinstance(result.get("errors"), list)
    ):
        raise RuntimeError("Atom Lifecycle returned no valid outcome")
    return result


def dispatch_lifecycle(owner, name, arguments):
    with (
        owner._interface_lock,
        owner.lifecycle_request(name, arguments) as (request, records),
    ):
        if "outcome" in request:
            return request
        try:
            snapshot = owner.lifecycle_snapshot
            if snapshot is not None:
                request["retained_capture"]["structure"] = snapshot.read_text(
                    encoding="utf-8"
                )
        except OSError, UnicodeError:
            return {
                "outcome": "failed",
                "errors": [
                    {
                        "code": "source_changed",
                        "message": "Structure snapshot is unavailable or invalid.",
                    }
                ],
            }
        try:
            outcome = _worker_outcome(request, records)
        except (OSError, RuntimeError, TypeError, ValueError) as error:
            print(
                f"Atom Lifecycle response unavailable: {error}",
                file=sys.stderr,
            )
            outcome = None
        return owner.complete_lifecycle(outcome)
