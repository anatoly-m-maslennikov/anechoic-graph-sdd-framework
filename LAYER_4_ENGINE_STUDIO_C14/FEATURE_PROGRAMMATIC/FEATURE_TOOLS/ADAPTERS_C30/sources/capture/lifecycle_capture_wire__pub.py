"""Transfer a retained carrier capture one record at a time."""

import base64
from datetime import date, datetime, time
import json
from pathlib import Path

from .native_capture_types import NativeCapture


_ROWS = ("atoms", "containment", "ingestion_issues")
_INDEXES = ("errors", "versions", "carrier_hashes", "classified_templates")


def _pack(value):
    """Escape carrier keys that could be mistaken for wire value markers."""
    if isinstance(value, dict):
        return {
            ("@" + key if key.startswith("@") else key): _pack(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_pack(item) for item in value]
    if isinstance(value, tuple):
        return {"@": ["tuple", [_pack(item) for item in value]]}
    if isinstance(value, bytes):
        return {"@": ["bytes", base64.b64encode(value).decode("ascii")]}
    if isinstance(value, (datetime, date, time)):
        return {"@": [type(value).__name__, value.isoformat()]}
    return value


_DECODE = {
    "tuple": tuple,
    "bytes": lambda data: base64.b64decode(data, validate=True),
    "datetime": datetime.fromisoformat,
    "date": date.fromisoformat,
    "time": time.fromisoformat,
}


def _unpack(value):
    if "@" in value:
        kind, payload = value["@"]
        if len(value) != 1 or kind not in _DECODE:
            raise ValueError("Invalid lifecycle capture value")
        return _DECODE[kind](payload)
    return {
        (key[1:] if key.startswith("@@") else key): item
        for key, item in value.items()
    }


unpack_capture_value = _unpack


def lifecycle_capture_records(capture):
    domains = capture.status_domains
    yield (
        "status_domains",
        None
        if domains is None
        else {
            family: sorted(statuses) for family, statuses in domains.items()
        },
    )
    for field in _ROWS:
        for row in getattr(capture, field):
            yield field, _pack(row)
    for field in _INDEXES:
        for key, value in getattr(capture, field).items():
            yield field, (key, _pack(value))


def read_lifecycle_capture(stream):
    field, domains = json.loads(stream.readline())
    if field != "status_domains":
        raise ValueError("Missing lifecycle capture header")
    rows = {field: [] for field in _ROWS}
    indexes = {field: {} for field in _INDEXES}
    for line in stream:
        frame = json.loads(line, object_hook=_unpack)
        if frame is None:
            return NativeCapture(
                **rows,
                **indexes,
                status_domains=None
                if domains is None
                else {
                    family: set(statuses)
                    for family, statuses in domains.items()
                },
            )
        field, value = frame
        if field in rows:
            rows[field].append(value)
        elif field in indexes:
            key, item = value
            if key in indexes[field]:
                raise ValueError("Duplicate lifecycle capture key")
            indexes[field][key] = item
        else:
            raise ValueError("Invalid lifecycle capture record")
    raise ValueError("Incomplete lifecycle capture")


def require_capture_binding(capture, selection, domains):
    manifest = selection.manifest_path
    relative = manifest.relative_to(selection.root).as_posix()
    versions = map(Path, capture.versions)
    if (
        capture.status_domains != domains
        or str(manifest) not in capture.versions
        or capture.carrier_hashes.get(relative) != selection.manifest_sha256
        or any(
            not path.is_relative_to(selection.root) or ".." in path.parts
            for path in versions
        )
    ):
        raise ValueError("Capture differs from the admitted Project")
