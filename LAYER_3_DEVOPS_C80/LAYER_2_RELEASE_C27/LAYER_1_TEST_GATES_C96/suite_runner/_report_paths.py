"""Create Test Gate report directories inside the selected Project."""

from pathlib import Path


def owned_temporary_root(root: Path, owner: str) -> Path:
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"invalid test report Project root: {root}")
    if owner not in {"reports", "runs"}:
        raise ValueError("invalid test output owner")
    temporary = root / ".anechoic_tmp"
    path = temporary / "tests" / owner
    for directory in (temporary, path.parent, path):
        if directory.is_symlink():
            raise ValueError(
                f"test report path contains a symlink: {directory}"
            )
        directory.mkdir(exist_ok=True)
    return path
