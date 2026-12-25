"""Bounded C203 source projection for one C201-owned watcher.

The owner starts the real watcher before foreground enumeration; this module
never closes it or consumes events during the foreground load.
"""

from .ANECHOIC_LOADER_C211.load_anechoic._file_capture import FileCapture
from .ANECHOIC_LOADER_C211.load_anechoic._types import Change
from ._watcher_changes import anechoic_changes


def initial_changes(admission):
    """Propose a foreground inventory; C211 independently enumerates on load."""
    return tuple(
        Change("created", path)
        for path in FileCapture(admission).initial_paths()
    )


class ProjectionError(ValueError):
    """Preserve a consumed batch when its watcher vocabulary is invalid."""

    def __init__(self, events):
        super().__init__("Invalid shared watcher batch")
        self.events = events


def watched_changes(
    watcher, project_root, roots, timeout, *, project_declaration=None
):
    """Return both the consumed raw batch and its admitted C211 projection."""
    events = tuple(watcher.changes(timeout=timeout))
    try:
        return events, anechoic_changes(
            project_root,
            roots,
            events,
            project_declaration=project_declaration,
        )
    except (ValueError, KeyError, TypeError) as error:
        raise ProjectionError(events) from error
