"""Validate watcher records and project changes into one control root."""

import datetime as dt
from pathlib import PurePosixPath

_OPERATIONS = {"create", "update", "rename", "move", "remove"}


def _path_value(value: object, field: str, *, required: bool) -> str | None:
    if value is None and not required:
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(
            f"{field} must be a non-empty string"
            if required
            else f"{field} must be a string or null"
        )
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"{field} must be valid UTF-8") from error
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{field} must be repository-relative")
    return value


def validate_change_record(value: object) -> dict[str, str | None]:
    """Validate the one four-field record shape shared by file and DuckDB."""
    fields = {"observed_at", "operation", "old_path", "new_path"}
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError("watcher change log is unavailable")
    observed_at, operation = value["observed_at"], value["operation"]
    if (
        not isinstance(observed_at, str)
        or not isinstance(operation, str)
        or operation not in _OPERATIONS
    ):
        raise ValueError("watcher change log is unavailable")
    try:
        timestamp = dt.datetime.fromisoformat(observed_at)
    except ValueError as error:
        raise ValueError("watcher change log is unavailable") from error
    if timestamp.tzinfo is None:
        raise ValueError("watcher change log is unavailable")
    old_path = _path_value(
        value["old_path"],
        "old_path",
        required=operation in {"remove", "rename", "move"},
    )
    new_path = _path_value(
        value["new_path"],
        "new_path",
        required=operation in {"create", "update", "rename", "move"},
    )
    if (operation in {"create", "update"} and old_path is not None) or (
        operation == "remove" and new_path is not None
    ):
        raise ValueError("watcher change log is unavailable")
    return {
        "observed_at": observed_at,
        "operation": operation,
        "old_path": old_path,
        "new_path": new_path,
    }


def _history_events(control_relative, events):
    """Validate both endpoints before filtering to the control root."""
    """Project changes into the control root and report a crossing move."""
    if not isinstance(events, list):
        raise ValueError("watcher events must be a list")  # noqa: TRY004
    control = PurePosixPath(control_relative)
    result = []
    crosses_control = False
    for event in events:
        if not isinstance(event, dict) or set(event) != {
            "operation",
            "old_path",
            "new_path",
        }:
            raise ValueError("watcher event is invalid")
        row = validate_change_record(
            {"observed_at": "2000-01-01T00:00:00+00:00", **event}
        )
        old, new = row["old_path"], row["new_path"]
        old_in = old is not None and PurePosixPath(old).is_relative_to(control)
        new_in = new is not None and PurePosixPath(new).is_relative_to(control)
        if not old_in and not new_in:
            continue
        operation = row["operation"]
        if operation in {"move", "rename"}:
            crosses_control |= old_in != new_in
            if not old_in:
                operation, old = "create", None
            elif not new_in:
                operation, new = "remove", None
            else:
                operation = (
                    "rename"
                    if PurePosixPath(old).parent == PurePosixPath(new).parent
                    else "move"
                )
        result.append(
            {"operation": operation, "old_path": old, "new_path": new}
        )
    return result, crosses_control
