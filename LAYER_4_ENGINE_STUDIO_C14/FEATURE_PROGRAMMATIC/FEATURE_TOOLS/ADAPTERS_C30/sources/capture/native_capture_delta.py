"""Capture addressed carrier changes without transferring retained rows."""

from pathlib import Path

from ...settings.project.manifest_pin__pub import check_native_manifest
from ..inventory.native_carrier_inventory import startup_reader
from ..inventory.native_source_rows__pub import _capture_changed
from ..snapshots.native_snapshot_paths import _relative
from .native_capture_changes import _changed_paths, _changed_scopes
from .native_capture_readers import _capture_inputs
from .native_capture_types import NativeCapture


def _prior(selection, prior):
    if not isinstance(prior, dict) or prior.keys() != {
        "paths",
        "versions",
        "hashes",
        "classified",
    }:
        raise ValueError("Invalid prior capture metadata")
    if not isinstance(prior["paths"], list):
        raise ValueError("Invalid prior paths")
    paths = {_relative(value).as_posix() for value in prior["paths"]}
    if len(paths) != len(prior["paths"]):
        raise ValueError("Duplicate prior path")
    manifest = selection.manifest_path.relative_to(selection.root).as_posix()
    addressed = paths | {manifest}
    indexes = {}
    for name in ("versions", "hashes", "classified"):
        value = prior[name]
        if not isinstance(value, dict):
            raise ValueError("Invalid prior capture index")
        if any(_relative(key).as_posix() not in addressed for key in value):
            raise ValueError("Prior metadata lacks an addressed path")
        indexes[name] = value
    versions = _versions(selection.root, indexes["versions"])
    for name in ("hashes", "classified"):
        if any(not isinstance(value, str) for value in indexes[name].values()):
            raise ValueError("Invalid prior capture index value")
    return (
        paths,
        versions,
        dict(indexes["hashes"]),
        dict(indexes["classified"]),
    )


def _versions(root, values):
    result = {}
    for path, version in values.items():
        if not isinstance(version, list) or any(
            type(v) is not int for v in version
        ):
            raise ValueError("Invalid prior carrier version")
        result[str(root / path)] = tuple(version)
    return result


def capture_delta(
    selection, paths, prior, *, domains, include_content_properties
):
    names, versions, hashes, classified = _prior(selection, prior)
    previous = NativeCapture([], [], {}, versions)
    reader = startup_reader(selection.root)
    manifest = check_native_manifest(reader, selection, previous)
    changed, input_paths = _changed_paths(reader, selection, names, paths)
    candidates, errors, issues, missing = {}, {}, [], []
    _capture_inputs(
        reader,
        selection,
        input_paths,
        manifest,
        True,
        previous,
        {name: (None, None) for name in names},
        candidates,
        errors,
        issues,
        versions,
        missing,
        hashes,
        include_content_properties=include_content_properties,
        domains=domains,
        classified=classified,
    )
    if _capture_changed(reader, missing, False):
        raise ValueError("Native Project carriers changed during capture")
    addressed = changed
    reused = sorted(
        path for path, row in candidates.items() if row == (None, None)
    )
    removed = sorted(
        path.relative_to(selection.root).as_posix() for path in missing
    )
    candidates = {
        path: row for path, row in candidates.items() if row != (None, None)
    }
    return {
        "scopes": sorted(
            path.as_posix()
            for path in _changed_scopes(
                selection.root, selection.control_root, selection, paths
            )
        ),
        "addressed": sorted(addressed),
        "reused": reused,
        "removed": removed,
        "candidates": candidates,
        "errors": errors,
        "issues": issues,
        "versions": {
            Path(name).relative_to(selection.root).as_posix(): version
            for name, version in reader.versions.items()
        },
        "hashes": {
            key: value for key, value in hashes.items() if key in addressed
        },
        "classified": {
            key: value for key, value in classified.items() if key in addressed
        },
    }
