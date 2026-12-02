"""Expire old Local Release scratch files and archived logs."""

import errno
import os
import stat
import time
from pathlib import Path

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    INSTALLATION_LOCK_PATH,
    LocalReleaseError,
    _owned_directory,
)

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    LEGACY_RELEASE_TEMP,
    RELEASE_LOGS,
    TEMP_RELEASE_STAGING,
)

from ..local_release_state import open_artifacts

_TMP = Path(".anechoic_tmp")
_DAY_NS = 24 * 60 * 60 * 10**9
_KEEP = {
    INSTALLATION_LOCK_PATH.relative_to(_TMP),
    Path("atom_lifecycle/write.lock"),
    Path("cache/uv"),
    Path("rmed-base-revise"),
    Path("workbench/playwright-browsers"),
    Path("workbench/extensions"),
}


def _remove_empty(directory, name, info):
    current = os.stat(name, dir_fd=directory, follow_symlinks=False)
    if not os.path.samestat(info, current):
        return 0
    try:
        os.rmdir(name, dir_fd=directory)
    except OSError as error:
        if error.errno != errno.ENOTEMPTY:
            raise
        return 0
    return 1


def _is_old(
    child: Path, modified: int, cutoff: int, report_grace: bool
) -> bool:
    if (
        report_grace
        and child.parent in {Path("test_reports"), Path("tests/reports")}
        and child.suffix == ".json"
    ):
        cutoff -= 5 * _DAY_NS
    return modified < cutoff


def _prune_directory(
    directory,
    name,
    info,
    child,
    cutoff,
    device,
    blocked,
    keep,
    old,
    report_grace,
):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    nested = os.open(name, flags, dir_fd=directory)
    try:
        if not os.path.samestat(info, os.fstat(nested)):
            return 0
        if not report_grace and len(child.parts) == 1:
            if any(
                os.stat(name, dir_fd=nested, follow_symlinks=False).st_mtime_ns
                >= cutoff
                for name in os.listdir(nested)
            ):
                return 0
        removed = _prune(
            nested, child, cutoff, device, blocked, keep, report_grace
        )
    finally:
        os.close(nested)
    if old:
        removed += _remove_empty(directory, name, info)
    return removed


def _prune(
    directory: int,
    relative: Path,
    cutoff: int,
    device: int,
    blocked: list[str],
    keep,
    report_grace: bool,
) -> int:
    removed = 0
    for name in os.listdir(directory):
        child = relative / name
        if child in keep:
            continue
        try:
            info = os.stat(name, dir_fd=directory, follow_symlinks=False)
            if info.st_dev != device:
                continue
            old = _is_old(child, info.st_mtime_ns, cutoff, report_grace)
            if stat.S_ISDIR(info.st_mode):
                removed += _prune_directory(
                    directory,
                    name,
                    info,
                    child,
                    cutoff,
                    device,
                    blocked,
                    keep,
                    old,
                    report_grace,
                )
            elif old and (
                stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode)
            ):
                os.unlink(name, dir_fd=directory)
                removed += 1
        except FileNotFoundError:
            continue
        except OSError as error:
            blocked.append(f"{child}: {error.strerror}")
    return removed


def _prune_root(root, relative, cutoff, keep, blocked):
    with _owned_directory(root, relative) as directory:
        return _prune(
            directory,
            Path(),
            cutoff,
            os.fstat(directory).st_dev,
            blocked,
            keep,
            relative == _TMP,
        )


def prune_temporary_files(
    root: Path, *, temporary_hours: int = 48, release_only: bool = False
) -> tuple[int, list[str]]:
    cutoff = time.time_ns() - temporary_hours * (_DAY_NS // 24)
    blocked: list[str] = []
    removed = 0
    roots = (
        (TEMP_RELEASE_STAGING, LEGACY_RELEASE_TEMP)
        if release_only
        else (_TMP,)
    )
    for relative in roots:
        if not os.path.lexists(root / relative):
            continue
        keep = _open_paths(root, relative)
        if not release_only:
            keep.update(_KEEP)
        try:
            removed += _prune_root(root, relative, cutoff, keep, blocked)
        except (OSError, LocalReleaseError) as error:
            blocked.append(f"{relative}: {error}")
    return removed, blocked


def prune_release_logs(
    root: Path, release_logs_days: int
) -> tuple[int, list[str]]:
    blocked: list[str] = []
    if not os.path.lexists(root / RELEASE_LOGS):
        return 0, blocked
    cutoff = time.time_ns() - release_logs_days * _DAY_NS
    removed = _prune_root(
        root, RELEASE_LOGS, cutoff, _open_paths(root, RELEASE_LOGS), blocked
    )
    return removed, blocked


def _open_paths(root, relative):
    keep = set()
    for stage, _, logs in open_artifacts(root):
        for value in (stage, *logs):
            if isinstance(value, str):
                path = Path(value)
                if relative in path.parents:
                    keep.add(path.relative_to(relative))
    return keep
