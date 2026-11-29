"""Copy regular files into an isolated canary Project."""

import os
from pathlib import Path
import shutil
import stat

from ._release_canary_support import CanaryError
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    ARCHIVE_DIRECTORY,
)


def _copy_tree(
    source: Path, destination: Path, *, skip_archives: bool = False
) -> None:
    if (
        source.is_symlink()
        or not source.is_dir()
        or destination.exists()
        or destination.is_symlink()
    ):
        raise CanaryError("canary-copy-unsafe")

    def fail(error):
        raise error

    for folder, directories, names in os.walk(
        source, followlinks=False, onerror=fail
    ):
        base = Path(folder)
        directories[:] = [
            name for name in directories if not _ignored(name, skip_archives)
        ]
        for name in directories + [
            name for name in names if not _ignored(name)
        ]:
            entry = base / name
            mode = entry.lstat().st_mode
            if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
                raise CanaryError("canary-copy-unsafe")
    shutil.copytree(
        source,
        destination,
        ignore=lambda _, names: [
            n for n in names if _ignored(n, skip_archives)
        ],
    )


def _ignored(name: str, skip_archives: bool = False) -> bool:
    return (
        name == ".DS_Store"
        or name.startswith(".env")
        or name.endswith(".env")
        or (skip_archives and name == ARCHIVE_DIRECTORY)
    )
