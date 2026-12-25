"""Run one Project-bound capture request on standard streams."""

import json
import os
import sys
from dataclasses import replace
from typing import Literal

from pydantic import BaseModel, ConfigDict

from ...settings.project.manifest_pin__pub import (
    NativeManifestChanged,
    check_native_manifest,
)
from ..inventory.native_carrier_inventory import startup_reader
from ..inventory.native_source_rows__pub import capture_native
from ..inventory.reader_filesystem import InventoryReadError
from ..snapshots.native_snapshot_paths import (
    _archive_directories,
    _relative,
    _selection,
)
from .lifecycle_capture_wire__pub import (
    _pack,
    lifecycle_capture_records,
)
from .native_capture_types import NativeCapture


class PriorMetadata(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    paths: list[str]
    versions: dict[str, list[int]]
    hashes: dict[str, str]
    classified: dict[str, str]


class DeltaRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    operation: Literal["capture_delta"]
    binding: dict[str, str]
    paths: list[str]
    prior: PriorMetadata
    domains: dict[str, list[str]] | None = None
    include_content_properties: bool | Literal["summary"] = True


class ManifestRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    operation: Literal["check_manifest"]
    binding: dict[str, str]
    manifest_version: list[int] | None = None


class CaptureRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    operation: Literal["capture"]
    binding: dict[str, str]
    domains: dict[str, list[str]] | None = None
    include_content_properties: bool | Literal["summary"] = True
    defer_archives: list[str] | None = None
    archive_roots: list[str] | None = None


def _domains(value):
    return (
        None
        if value is None
        else {key: set(items) for key, items in value.items()}
    )


def _check_manifest(request, output):
    selection = _selection(request.binding)
    version = request.manifest_version
    prior = (
        None
        if version is None
        else NativeCapture(
            [], [], {}, {str(selection.manifest_path): tuple(version)}
        )
    )
    raw = check_native_manifest(
        startup_reader(selection.root), selection, prior
    )
    result = "unchanged" if raw is None else "verified"
    output.write(json.dumps({"result": result}) + "\n")


def _capture_delta(request, output):
    from .native_capture_delta import capture_delta

    selection = _selection(request.binding)
    delta = capture_delta(
        selection,
        {_relative(path) for path in request.paths},
        request.prior.model_dump(),
        domains=_domains(request.domains),
        include_content_properties=request.include_content_properties,
    )
    output.write('{"result":"capture_delta"}\n')
    for field, values in delta.items():
        if isinstance(values, dict):
            values = sorted(values.items())
        for value in values:
            output.write(json.dumps([field, _pack(value)]) + "\n")
    output.write("null\n")


def _capture(request, output):
    selection = _selection(request.binding)
    deferred = request.defer_archives
    archives = request.archive_roots
    deferred_roots = (
        None
        if deferred is None
        else set(_archive_directories(selection, deferred))
    )
    capture = capture_native(
        selection,
        domains=_domains(request.domains),
        include_content_properties=request.include_content_properties,
        defer_archives=deferred_roots,
        archive_roots=None
        if archives is None
        else _archive_directories(selection, archives),
    )
    if deferred_roots is not None:
        capture = replace(
            capture,
            deferred_archives=tuple(
                sorted(
                    root.relative_to(selection.root).as_posix()
                    for root in deferred_roots
                )
            ),
        )
    output.write('{"result":"capture"}\n')
    for record in lifecycle_capture_records(capture):
        output.write(json.dumps(record) + "\n")
    output.write("null\n")


def run(stream, output):
    request = json.loads(stream.readline())
    if not isinstance(request, dict):
        raise ValueError("Invalid capture request fields")
    operation = request.get("operation")
    try:
        if operation == "check_manifest":
            _check_manifest(ManifestRequest.model_validate(request), output)
        elif operation == "capture_delta":
            _capture_delta(DeltaRequest.model_validate(request), output)
        elif operation == "capture":
            _capture(CaptureRequest.model_validate(request), output)
        else:
            raise ValueError("Invalid capture operation")
    except InventoryReadError as error:
        path = error.path.relative_to(request["binding"]["root"]).as_posix()
        output.write(json.dumps({"result": operation}) + "\n")
        output.write(
            json.dumps(["discovery_error", [path, str(error)]]) + "\n"
        )
        output.write("null\n")


def main():
    try:
        run(sys.stdin.buffer, sys.stdout)
    except Exception as error:
        if isinstance(error, NativeManifestChanged):
            print(
                json.dumps(
                    {
                        "error": {
                            "type": "NativeManifestChanged",
                            "message": str(error),
                        }
                    }
                ),
                flush=True,
            )
        print(
            json.dumps(
                {
                    "capture_process": {
                        "pid": os.getpid(),
                        "parent_pid": os.getppid(),
                    },
                    "error": {
                        "type": type(error).__name__,
                        "message": str(error),
                    },
                }
            ),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
