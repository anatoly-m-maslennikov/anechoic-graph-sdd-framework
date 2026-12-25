"""Measure source Statements, parameters, and control-flow nesting."""

import ast
import json
import subprocess
import sys
import tokenize
from pathlib import Path

from pydantic import TypeAdapter

from . import source_debt
from . import source_inventory__shared as sources

LIMITS = {
    "module_statements": 150,
    "function_statements": 25,
    "nesting": 4,
    "parameters": 5,
}
_LABELS = {
    "module_statements": "statements",
    "function_statements": "statements",
    "nesting": "control-flow nesting levels",
    "parameters": "parameters",
}
_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
_SCOPES = (*_FUNCTIONS, ast.ClassDef)
_CONTROL_FLOW = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.Try,
    ast.TryStar,
    ast.Match,
)
_WEB = {
    ".js",
    ".mjs",
    ".cjs",
    ".jsx",
    ".ts",
    ".mts",
    ".cts",
    ".tsx",
    ".svelte",
}
type FunctionSize = tuple[int, str, int, int, int]
type SourceSize = tuple[int, list[FunctionSize]]
_WEB_SIZES = TypeAdapter(list[SourceSize])


def _body(node):
    return node.body[1:] if ast.get_docstring(node) is not None else node.body


def _statements(node, *, nested):
    if isinstance(node, ast.Lambda):
        return int(nested)
    count = int(isinstance(node, ast.stmt))
    if isinstance(node, (ast.Module, *_SCOPES)):
        children = _body(node) if nested else ()
    else:
        children = ast.iter_child_nodes(node)
    return count + sum(_statements(child, nested=nested) for child in children)


def _nesting_depth(node):
    if isinstance(node, _SCOPES):
        return 0
    level = int(isinstance(node, _CONTROL_FLOW))
    elif_node = None
    if isinstance(node, ast.If) and len(node.orelse) == 1:
        candidate = node.orelse[0]
        if (
            isinstance(candidate, ast.If)
            and node.col_offset == candidate.col_offset
        ):
            elif_node = candidate
    return max(
        [level]
        + [
            level + _nesting_depth(child) - (child is elif_node)
            for child in ast.iter_child_nodes(node)
            if isinstance(child, (ast.stmt, ast.ExceptHandler, ast.match_case))
        ]
    )


def _class_members(node):
    if isinstance(node, _FUNCTIONS):
        yield node
    elif not isinstance(node, ast.ClassDef):
        for child in ast.iter_child_nodes(node):
            yield from _class_members(child)


def _has_receiver(method):
    return all(
        (getattr(decorator, "id", None) or getattr(decorator, "attr", None))
        != "staticmethod"
        for decorator in method.decorator_list
    )


def _parameter_count(args, receiver):
    positional = len(args.posonlyargs) + len(args.args)
    return (
        positional
        + len(args.kwonlyargs)
        + (args.vararg is not None)
        + (args.kwarg is not None)
        - bool(receiver and positional)
    )


def python_size(path, source) -> SourceSize:
    tree = ast.parse(source, filename=str(path))
    nodes = list(ast.walk(tree))
    receivers = {
        method
        for node in nodes
        if isinstance(node, ast.ClassDef)
        for statement in node.body
        for method in _class_members(statement)
        if _has_receiver(method)
    }
    functions = [
        (
            node.lineno,
            node.name,
            sum(
                _statements(statement, nested=False)
                for statement in _body(node)
            ),
            max(map(_nesting_depth, node.body), default=0),
            _parameter_count(node.args, node in receivers),
        )
        for node in nodes
        if isinstance(node, _FUNCTIONS)
    ]
    functions.extend(
        (node.lineno, "<lambda>", 1, 0, _parameter_count(node.args, False))
        for node in nodes
        if isinstance(node, ast.Lambda)
    )
    return _statements(tree, nested=True), functions


def web_sizes(root, files):
    script = sources.FRONTEND / "scripts/source-function-sizes.ts"
    result = subprocess.run(
        ("node", str(root / script)),
        input=json.dumps(files),
        encoding="utf-8",
        stdout=subprocess.PIPE,
        check=True,
        timeout=60,
    )
    return _WEB_SIZES.validate_json(result.stdout)


def _measurements(root, *, roots=sources.CODE_ROOTS):
    web = []
    for relative in sources.source_paths(root, _WEB | {".py"}, roots):
        path = root / relative
        if path.resolve() != path:
            raise ValueError(
                f"{relative}: source path traverses a symbolic link"
            )
        if not path.is_file():
            continue
        with (
            tokenize.open(path)
            if path.suffix == ".py"
            else path.open(encoding="utf-8") as stream
        ):
            content = stream.read()
        if path.suffix == ".py":
            yield relative.as_posix(), python_size(relative, content)
        else:
            web.append({"path": relative.as_posix(), "source": content})
    if web:
        for file, size in zip(web, web_sizes(root, web), strict=True):
            yield file["path"], size


def _diagnostics(root, enabled, *, roots=None):
    measurements = (
        _measurements(root, roots=roots)
        if roots is not None
        else _measurements(root)
    )
    for path, (module, functions) in measurements:
        if (
            "module_statements" in enabled
            and module > LIMITS["module_statements"]
        ):
            yield "module_statements", path, "Module", module
        for line, name, *sizes in sorted(functions):
            for metric, size in zip(tuple(LIMITS)[1:], sizes, strict=True):
                if metric in enabled and size > LIMITS[metric]:
                    yield metric, f"{path}:{line}", name, size


def check(root: Path, modes=None, *, record=None, roots=None) -> int:
    selected = modes or {}
    scope = {"roots": roots} if roots is not None else {}
    if selected.get("technical_debt") == "report":
        source_debt.check(root, record=record, **scope)
    enabled = {
        name: selected.get(name, "warning")
        for name in LIMITS
        if selected.get(name) != "off"
    }
    if not enabled:
        return 0
    findings = {name: [] for name in enabled}
    try:
        print("Static check: size and complexity", flush=True)
        for metric, location, name, size in _diagnostics(
            root, enabled, **scope
        ):
            mode = enabled[metric]
            line = (
                f"{location}: {mode}: {name} has {size} {_LABELS[metric]} "
                f"(maximum {LIMITS[metric]})"
            )
            print(line, file=sys.stderr)
            findings[metric].append(line)
    except (
        OSError,
        ValueError,
        SyntaxError,
        subprocess.SubprocessError,
    ) as error:
        print(f"Static size check failed: {error}", file=sys.stderr)
        return 2
    if record is not None:
        for metric, rows in findings.items():
            record(
                metric,
                enabled[metric],
                int(bool(rows)),
                stderr="\n".join(rows),
                findings=len(rows),
            )
    return int(
        any(
            rows and enabled[metric] == "error"
            for metric, rows in findings.items()
        )
    )
