"""Legacy C30 import and bounded-read command over Studio's File Adapter."""

import os as os
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from ENGINE_STUDIO_C200.LIBRARIES.FILE_ADAPTER_C210.file_adapter__shared import (  # noqa: E402
    CEILINGS,
    LimitReached,
    ReadContext,
    ReadFailure,
    TemporaryBoundaryError,
    open_regular,
    protected,
    validate_directory_components,
)

__all__ = [
    "CEILINGS",
    "LimitReached",
    "ReadContext",
    "ReadFailure",
    "open_regular",
    "protected",
    "TemporaryBoundaryError",
    "validate_directory_components",
]


def _main(argv: list[str]) -> int:
    """Read one explicitly named file with a small, fixed ceiling."""
    if (
        len(argv) != 2
        or argv[0] != "--read-bounded"
        or not Path(argv[1]).is_absolute()
    ):
        return 2
    limits = {**CEILINGS, "max_file_bytes": 65536}
    try:
        raw = ReadContext(roots=["/"], limits=limits).read(Path(argv[1]))
        sys.stdout.buffer.write(raw)
        return 0
    except OSError, ValueError, LimitReached:
        return 1


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
