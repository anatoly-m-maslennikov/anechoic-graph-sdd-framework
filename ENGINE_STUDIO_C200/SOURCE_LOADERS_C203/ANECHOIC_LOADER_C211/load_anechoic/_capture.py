"""Adapt carrier parsing to the C211 watcher and File Adapter ports."""

import json
from datetime import date
from pathlib import Path

from ENGINE_STUDIO_C200.LIBRARIES._carrier_syntax import (
    CarrierError,
    parse_carrier_syntax,
)
from ENGINE_STUDIO_C200.LIBRARIES._markdown_content import (
    content_lines,
    parse_content,
)

from ._types import (
    Capture,
    CapturedChange,
    IngestionIssue,
    Removed,
    StagedAtom,
)


def _yaml_value(value):
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError("Not a JSON carrier value")


def _parse(raw, path):
    filename = path.rsplit("/", 1)[-1]
    try:
        _, _, body, header = parse_carrier_syntax(raw, Path(path))
        lines = content_lines(body)
        content = {}
        for record in parse_content(body, tolerate_duplicate_siblings=True):
            if len(record["property_path"]) != 1:
                continue
            heading = record["heading"]
            if heading in content:
                raise CarrierError(
                    "CARRIER_INVALID", "Repeated authored section heading."
                )
            content[heading] = "".join(
                lines[record["_body_start_line"] : record["_end_line"]]
            ).strip("\n")
        header = json.loads(
            json.dumps(header, default=_yaml_value, allow_nan=False)
        )
        return StagedAtom(filename, path, header, content)
    except CarrierError as err:
        return IngestionIssue(filename, path, err.code, str(err))
    except TypeError, ValueError:
        return IngestionIssue(
            filename,
            path,
            "CARRIER_INVALID",
            "Carrier values cannot be represented in staging JSON.",
        )


def capture_carriers(request, read_file, *, enumerated_roots=None):
    """Read only admitted event paths; do not infer full enumeration from the request."""
    changes = []
    for change in request.changes:
        if change.kind == "removed":
            carrier = Removed(change.path)
        else:
            path = change.to_path if change.kind == "renamed" else change.path
            carrier = _parse(read_file(path), path)
        changes.append(CapturedChange(change, carrier))
    return Capture(tuple(changes), enumerated_roots)
