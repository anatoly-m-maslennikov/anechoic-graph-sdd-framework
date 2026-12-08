"""Report provably unused local bindings and bounded dead computations."""

import ast
import subprocess
import symtable
import sys
from types import SimpleNamespace

from . import dead_computations, dead_value_flow
from . import source_inventory__shared as inventory


def tables(table):
    yield table
    for child in table.get_children():
        yield from tables(child)


def captures(table):
    return {
        symbol.get_name()
        for child in table.get_children()
        for nested in tables(child)
        for symbol in nested.get_symbols()
        if symbol.is_free()
    }


def named_locals(table, node):
    captured = captures(table)
    local = {
        symbol.get_name()
        for symbol in table.get_symbols()
        if symbol.is_local() and symbol.get_name() not in captured
    }
    unread = {
        symbol.get_name()
        for symbol in table.get_symbols()
        if symbol.get_name() in local and not symbol.is_referenced()
    }
    reads = {
        item.id
        for statement in node.body
        for item in dead_value_flow.walk(statement)
        if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load)
    }
    return local, unread - reads


def available_builtins(tree, symbols):
    if any(
        isinstance(item, ast.ImportFrom)
        and any(alias.name == "*" for alias in item.names)
        or isinstance(item, ast.Name)
        and item.id in {"exec", "globals"}
        for item in ast.walk(tree)
    ):
        return frozenset()
    writes = {
        symbol.get_name()
        for symbol in symbols.get_symbols()
        if symbol.is_assigned() or symbol.is_imported()
    }
    writes.update(
        name
        for item in ast.walk(tree)
        if isinstance(item, ast.Global)
        for name in item.names
    )
    return dead_computations.BINDINGS - writes


def source_findings(path, source):
    tree = ast.parse(source, filename=str(path))
    symbols = symtable.symtable(source, str(path), "exec")
    builtins = available_builtins(tree, symbols)
    scopes = {
        (table.get_name(), table.get_lineno()): table
        for table in tables(symbols)
        if table.get_type() == symtable.SymbolTableType.FUNCTION
    }
    for node in ast.walk(tree):
        if not isinstance(node, dead_value_flow.FUNCTIONS):
            continue
        table = scopes.get((node.name, node.lineno))
        if table is None:
            continue
        shadowed = {
            symbol.get_name()
            for symbol in table.get_symbols()
            if symbol.is_local() or symbol.is_free()
        }
        for site, rule, detail in dead_value_flow.flow(
            node, *named_locals(table, node), builtins - shadowed
        ):
            yield {
                "path": path.as_posix(),
                "line": site.lineno,
                "function": node.name,
                "rule": rule,
                "status": (
                    "unverified"
                    if rule in {"unused-local-value", "overwritten-value"}
                    else "confirmed"
                ),
                "message": detail,
            }


def scan(root):
    paths = inventory.source_paths(root, {".py"}, roots=())
    report = SimpleNamespace(files=0, findings=[], errors=[])
    for path in paths:
        source = root / path
        if not source.is_file() or source.resolve() != source:
            continue
        report.files += 1
        try:
            report.findings.extend(source_findings(path, source.read_bytes()))
        except (OSError, ValueError, SyntaxError) as error:
            report.errors.append(f"{path}: {error}")
    return report


def check(root):
    try:
        report = scan(root.resolve())
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Python dead ends check failed: {error}", file=sys.stderr)
        return 2
    confirmed = [
        item for item in report.findings if item["status"] == "confirmed"
    ]
    unverified = len(report.findings) - len(confirmed)
    for item in confirmed:
        print(
            f"{item['path']}:{item['line']}: {item['rule']}: {item['message']}",
            file=sys.stderr,
        )
    for error in report.errors:
        print(f"Python dead ends check failed: {error}", file=sys.stderr)
    print(
        f"Python dead ends: {len(confirmed)} confirmed, {unverified} unverified in {report.files} files"
    )
    return 2 if report.errors else int(bool(confirmed))
