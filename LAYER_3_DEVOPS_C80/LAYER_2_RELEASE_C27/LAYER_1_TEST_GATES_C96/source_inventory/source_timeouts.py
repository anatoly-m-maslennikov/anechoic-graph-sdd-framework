"""Find ad-hoc Python timeouts."""

import ast
import sys
import tokenize
from pathlib import Path
from subprocess import SubprocessError

from . import source_inventory__shared as sources
from .timeout_syntax import _violations as _violations


_SETTINGS_DEFINITIONS = Path(
    "LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7/_timeout_settings.py"
)


def findings(root: Path) -> list[str]:
    reports = []
    for relative in sources.source_paths(root, {".py"}, roots=(".",)):
        path = root / relative
        if path.resolve() != path:
            raise ValueError(
                f"{relative}: source path traverses a symbolic link"
            )
        if not path.is_file():
            continue
        with tokenize.open(path) as file:
            tree = ast.parse(file.read(), filename=str(relative))
        if relative == _SETTINGS_DEFINITIONS:
            for item in tree.body:
                if isinstance(item, ast.ClassDef) and item.name in {
                    "TimeoutSettings", "ContainerStartupSettings"
                }:
                    item.body = [
                        node for node in item.body
                        if not isinstance(node, ast.AnnAssign)
                    ]
        reports.extend(
            f"{relative}:{node.lineno}: {use} sets an ad-hoc timeout"
            for node, use in _violations(tree)
        )
    return sorted(set(reports))


def check(root: Path) -> int:
    try:
        reports = findings(root)
    except (OSError, ValueError, SyntaxError, SubprocessError) as error:
        print(f"Static timeout check failed: {error}", file=sys.stderr)
        return 2
    for report in reports:
        print(report, file=sys.stderr)
    return int(bool(reports))
