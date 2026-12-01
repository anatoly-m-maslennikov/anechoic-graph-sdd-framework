"""Verify one selected Project Manifest against its admitted pin."""

from hashlib import sha256
from typing import Any

from ...ADAPTERS_C30__pub import ReadContext
from ...sources.capture.native_capture_types import NativeCapture


class NativeManifestChanged(ValueError):
    """The capture no longer matches its validated Project Manifest."""


def check_native_manifest(
    reader: ReadContext, selection: Any, previous: NativeCapture | None
) -> bytes | None:
    try:
        raw = reader.read(
            selection.manifest_path,
            metadata_guard=previous is not None,
            skip_version=previous.versions.get(str(selection.manifest_path))
            if previous
            else None,
        )
    except FileNotFoundError as error:
        raise NativeManifestChanged(
            "Selected native Project Manifest moved or was removed"
        ) from error
    if (
        raw is not None
        and sha256(raw).hexdigest() != selection.manifest_sha256
    ):
        raise NativeManifestChanged("Selected native Project Manifest changed")
    return raw
