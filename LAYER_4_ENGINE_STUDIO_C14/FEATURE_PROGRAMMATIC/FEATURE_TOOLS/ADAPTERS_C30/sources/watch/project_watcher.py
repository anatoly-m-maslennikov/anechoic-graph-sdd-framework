"""Start the watcher for one admitted Project."""

import os
from pathlib import PurePosixPath
import sys

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    excluded_source_path,
)

from .source_watcher__pub import SourceWatcher


def watch_project(selection, snapshot, *, realization):
    poll_bind_mount = (
        sys.platform == "darwin"
        or os.environ.get("ANECHOIC_RUNTIME_NAMESPACE") == "docker"
    )
    whole_project = realization or snapshot is not None

    def exclude(relative):
        if PurePosixPath(relative).is_relative_to(selection.control_relative):
            return False
        return not realization or excluded_source_path(
            relative, directory=True
        )

    watcher = SourceWatcher(
        selection.root,
        selection.control_root,
        watch_root_files=True,
        implementation_root=selection.root if whole_project else None,
        exclude_directory=exclude if whole_project else None,
        additional_directory=snapshot.parent if snapshot is not None else None,
        poll_bind_mount=poll_bind_mount,
    )
    watcher.start()
    return watcher


def changed_project_directories(selection, batch):
    paths = {
        PurePosixPath(raw)
        for event in batch
        for key in ("old_path", "new_path")
        if (raw := event.get(key)) is not None
    }
    return {
        path.as_posix()
        for path in paths
        if path.is_relative_to(selection.control_relative)
        and ".." not in path.parts
        and path.suffix != ".md"
        and (directory := selection.root / path).is_dir()
        and directory.resolve().is_relative_to(selection.root)
    }
