"""Check writes, private access and mutable references in Python source."""

from pathlib import Path
from subprocess import SubprocessError
import sys

from .encapsulation_access import diagnostics
from . import source_inventory__shared as sources


def scan_project(root: Path) -> tuple[int, list[str]]:
    root = root.resolve()
    reports = []
    scanned = 0
    for relative in sources.python_paths(root):
        tree = sources.parse_python(root, relative)
        scanned += 1
        reports.extend(
            f"{relative}:{line}:{column}: [{kind}] {name}"
            for line, column, kind, name in diagnostics(tree)
        )
    return scanned, reports


def check(root: Path) -> int:
    try:
        scanned, reports = scan_project(root)
    except (OSError, ValueError, SyntaxError, SubprocessError) as error:
        print(
            f"Static Python encapsulation check failed: {error}",
            file=sys.stderr,
        )
        return 2
    for report in reports:
        print(report, file=sys.stderr)
    print(
        f"Static Python encapsulation: {scanned} Python files, {len(reports)} findings"
    )
    return int(bool(reports))
