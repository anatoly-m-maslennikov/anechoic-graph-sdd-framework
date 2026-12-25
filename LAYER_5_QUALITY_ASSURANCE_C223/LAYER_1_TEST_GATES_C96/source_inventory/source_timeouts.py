"""Find ad-hoc Python timeouts."""

import ast
import sys
import tokenize
from pathlib import Path
from subprocess import SubprocessError

from . import source_inventory__shared as sources
from .timeout_syntax import _violations as _violations


def _test_file(path):
    test_owned = {"source_inventory", "language_checks", "suite_runner"}
    if "LAYER_1_TEST_GATES_C96" in path.parts:
        return True
    if path.parts[0] == "ENGINE_STUDIO_C200" and (
        "tests" in path.parts[:-1]
        or path.parts[1:] == ("PROCESSORS_C204", "verify_core.py")
    ):
        return True
    if path.name.startswith("test_") or any(
        part.endswith("__tests") for part in path.parts
    ):
        return True
    return "FEATURE_PROJECT_TOOLS" in path.parts and (
        test_owned.intersection(path.parts)
        or path.name.startswith("_release_canary")
    )


def findings(root: Path, *, roots=None) -> list[str]:
    reports = []
    scope = {"roots": roots} if roots is not None else {}
    for relative in sources.source_paths(root, {".py"}, **scope):
        if _test_file(relative) or relative.name == "_timeout_settings.py":
            continue
        path = root / relative
        if path.resolve() != path:
            raise ValueError(
                f"{relative}: source path traverses a symbolic link"
            )
        if not path.is_file():
            continue
        with tokenize.open(path) as file:
            tree = ast.parse(file.read(), filename=str(relative))
        for node, use in _violations(tree):
            assert node is not None
            reports.append(
                f"{relative}:{node.lineno}: {use} sets an ad-hoc timeout"
            )
    return sorted(set(reports))


def check(root: Path, *, roots=None) -> int:
    try:
        reports = (
            findings(root, roots=roots)
            if roots is not None
            else findings(root)
        )
    except (OSError, ValueError, SyntaxError, SubprocessError) as error:
        print(f"Static timeout check failed: {error}", file=sys.stderr)
        return 2
    for report in reports:
        print(report, file=sys.stderr)
    return int(bool(reports))
