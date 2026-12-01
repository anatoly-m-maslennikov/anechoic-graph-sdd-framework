"""Prepare and merge addressed capture facts without opening Project files."""

import json
from pathlib import PurePosixPath
from typing import Any

from pydantic import BaseModel, ConfigDict

from .lifecycle_capture_wire__pub import (
    raise_capture_discovery_error,
    unpack_capture_value,
)
from .native_capture_changes import _unique_revisions


class CaptureDelta(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    scopes: list[str]
    addressed: list[str]
    reused: list[str]
    removed: list[str]
    candidates: dict[str, tuple[dict[str, Any], dict[str, Any]]]
    errors: dict[str, str]
    versions: dict[str, tuple[int, ...]]
    hashes: dict[str, str]
    classified: dict[str, str]
    issues: list[dict[str, Any]]


_INDEXES = ("candidates", "errors", "versions", "hashes", "classified")
_RECORDS = ("scopes", "addressed", "reused", "removed", "issues")


def read_capture_delta(stream):
    indexes = {name: {} for name in _INDEXES}
    records = {name: [] for name in _RECORDS}
    for line in stream:
        frame = json.loads(line, object_hook=unpack_capture_value)
        if frame is None:
            return CaptureDelta.model_validate(indexes | records)
        field, value = frame
        if field == "discovery_error":
            raise_capture_discovery_error(value)
        if field in records:
            records[field].append(value)
        elif field in indexes:
            key, item = value
            if key in indexes[field]:
                raise ValueError("Duplicate capture delta index key")
            indexes[field][key] = item
        else:
            raise ValueError("Invalid capture delta field")
    raise ValueError("Incomplete capture delta")


def delta_prior(capture, project_root, manifest, paths):
    names = {
        row["source_path"] for row in capture.atoms
    } | capture.errors.keys()
    scopes = {str(path) for path in paths}
    prefixes = tuple(path + "/" for path in scopes)
    addressed = {
        name for name in names if name in scopes or name.startswith(prefixes)
    }
    manifest_name = manifest.relative_to(project_root).as_posix()
    versions = {
        name: capture.versions[str(project_root / name)]
        for name in addressed | {manifest_name}
        if str(project_root / name) in capture.versions
    }
    return {
        "paths": sorted(addressed),
        "versions": versions,
        "hashes": {
            name: capture.carrier_hashes[name]
            for name in addressed
            if name in capture.carrier_hashes
        },
        "classified": {
            name: capture.classified_templates[name]
            for name in addressed
            if name in capture.classified_templates
        },
    }


def require_delta_scope(delta, paths, manifest):
    scopes = set(paths)
    addressed = set(delta.addressed)
    if set(delta.scopes) != scopes or not scopes:
        raise ValueError("Capture delta differs from the requested scopes")
    prefixes = tuple(path + "/" for path in scopes)
    for name in addressed:
        path = PurePosixPath(name)
        if (
            path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != name
            or (name not in scopes and not name.startswith(prefixes))
        ):
            raise ValueError(
                "Capture delta contains a path outside its scopes"
            )
    changed = (
        set(delta.reused)
        | set(delta.removed)
        | delta.candidates.keys()
        | delta.errors.keys()
        | delta.hashes.keys()
        | delta.classified.keys()
        | {issue.get("relative_path") for issue in delta.issues}
    )
    if (
        not changed <= addressed
        or delta.versions.keys() - {manifest} - addressed
    ):
        raise ValueError("Capture delta contains an unaddressed change")
    if any(
        name != row.get("source_path")
        for name, (row, _) in delta.candidates.items()
    ):
        raise ValueError("Capture delta has inconsistent carrier paths")


def merge_delta(capture, delta, project_root, manifest, domains):
    addressed = set(delta.addressed)
    replaced = addressed - set(delta.reused)
    candidates = {
        row["source_path"]: (row, edge)
        for row, edge in zip(capture.atoms, capture.containment, strict=True)
        if row["source_path"] not in replaced
    }
    candidates.update(delta.candidates)
    errors = {
        path: error
        for path, error in capture.errors.items()
        if path not in replaced
    }
    errors.update(delta.errors)
    issues = [
        issue
        for issue in capture.ingestion_issues
        if issue["relative_path"] in capture.errors
        and issue["relative_path"] not in replaced
    ]
    issues.extend(delta.issues)
    versions = dict(capture.versions)
    for name in delta.removed:
        versions.pop(str(project_root / name), None)
    versions.update(
        (str(project_root / name), version)
        for name, version in delta.versions.items()
    )
    hashes = {
        path: value
        for path, value in capture.carrier_hashes.items()
        if path not in addressed
    }
    hashes.update(delta.hashes)
    classified = {
        path: value
        for path, value in capture.classified_templates.items()
        if path not in addressed
    }
    classified.update(delta.classified)
    return _unique_revisions(
        candidates,
        errors,
        versions,
        issues,
        hashes,
        manifest.relative_to(project_root).as_posix(),
        domains,
        classified,
    )
