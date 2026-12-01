"""Read addressed source facts from a short-lived Project capture process."""

from contextlib import closing
from functools import partial

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)

from ...settings.project.manifest_pin__pub import NativeManifestChanged
from .capture_basis__pub import (
    capture_request as capture_request,
)
from .capture_basis__pub import (
    projection_capture_request as projection_capture_request,
)
from .lifecycle_capture_wire__pub import read_lifecycle_capture
from .native_capture_merge__pub import (
    merge_delta,
    read_capture_delta,
)
from .native_capture_types import NativeCapture as NativeCapture

_MODULE = (
    "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture."
    "native_capture_process"
)


def _response(operation, header, stream):
    if "error" in header:
        error = header["error"]
        if error["type"] == "NativeManifestChanged":
            raise NativeManifestChanged(error["message"])
        raise ValueError("Invalid capture process error")
    if header != {"result": operation}:
        raise ValueError("Unexpected capture process reply")
    return (
        read_capture_delta(stream)
        if operation == "capture_delta"
        else read_lifecycle_capture(stream)
    )


def capture_worker(operation):
    return JsonLineClient(
        _MODULE,
        name="Project capture",
        timeout_name="work" if operation == "capture_delta" else None,
    )


def _capture(request, client):
    operation = request["operation"]
    read_stream = partial(_response, operation)
    if client is not None:
        return client.request(request, read_stream=read_stream)
    with closing(capture_worker(operation)) as local:
        return local.request(request, read_stream=read_stream)


def capture_project(
    selection, *, previous=None, paths=None, domains=None, client=None
):
    request = projection_capture_request(
        selection, previous=previous, paths=paths, domains=domains
    )
    result = _capture(request, client)
    if request["operation"] == "capture":
        return result
    return merge_delta(
        previous,
        result,
        selection.root,
        selection.manifest_path,
        previous.status_domains if domains is None else domains,
    )
