"""Run module encapsulation against the Static source inventory."""

from subprocess import SubprocessError
import sys

from ..source_inventory import source_inventory__shared as sources
from .module_access import diagnostics
from .module_symbols import (
    ImportGraph,
    Scope as Scope,
    imported as imported,
    visible_imports as visible_imports,
)


def scan_project(root, resolve_imports):
    root = root.resolve()
    paths = list(sources.python_paths(root))
    graph = ImportGraph(
        resolve_imports(
            {
                "operation": "python_module_bindings",
                "paths": [path.as_posix() for path in paths],
            }
        )
    )
    findings = []
    for path in paths:
        tree = sources.parse_python(root, path)
        findings.extend(
            (path, line, column, kind, detail)
            for line, column, kind, detail in diagnostics(
                path.as_posix(), tree, graph
            )
        )
    return len(paths), findings


def check(root, resolve_imports):
    try:
        scanned, findings = scan_project(root, resolve_imports)
    except (OSError, ValueError, SyntaxError, SubprocessError) as error:
        print(f"Static module encapsulation failed: {error}", file=sys.stderr)
        return 2
    for path, line, column, kind, detail in findings:
        print(f"{path}:{line}:{column}: [{kind}] {detail}", file=sys.stderr)
    print(
        f"Static module encapsulation: {scanned} Python files, {len(findings)} findings"
    )
    return int(bool(findings))
