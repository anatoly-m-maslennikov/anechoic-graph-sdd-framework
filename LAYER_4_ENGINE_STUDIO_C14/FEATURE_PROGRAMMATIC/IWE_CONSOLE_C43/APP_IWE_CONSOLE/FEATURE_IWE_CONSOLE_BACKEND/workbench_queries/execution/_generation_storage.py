"""Hand off a settled Python-owned database to the query owner."""

import os
import stat
from pathlib import Path

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


def finish_generation(candidate: Path, target: Path, status: int) -> None:
    """Move only a closed generation, without replacing an existing target."""
    if type(status) is not int or status != 0:
        raise WorkbenchUnavailableError(
            "Python generation owner did not settle successfully"
        )
    try:
        info = candidate.lstat()
    except OSError as error:
        raise WorkbenchUnavailableError(
            "Python generation is unavailable"
        ) from error
    wal = candidate.with_suffix(".duckdb.wal")
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_uid != os.getuid()
        or info.st_size == 0
        or wal.exists()
        or wal.is_symlink()
    ):
        raise WorkbenchUnavailableError(
            "Python generation is incomplete or unsafe"
        )
    os.link(candidate, target, follow_symlinks=False)
    linked = target.lstat()
    if (linked.st_dev, linked.st_ino) != (info.st_dev, info.st_ino):
        raise WorkbenchUnavailableError("Python generation identity changed")
    candidate.unlink()
