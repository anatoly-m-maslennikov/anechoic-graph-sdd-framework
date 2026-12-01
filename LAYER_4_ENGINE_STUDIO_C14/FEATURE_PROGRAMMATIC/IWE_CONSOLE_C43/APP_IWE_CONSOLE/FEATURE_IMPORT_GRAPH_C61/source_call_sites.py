"""Collect call occurrences without evaluating Project source."""

import ast
from collections import Counter


def _name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute) and (base := _name(node.value)):
        return f"{base}.{node.attr}"
    return ""


def _literal(node, constants):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return constants.get(node.id)
    return None


def _local_name(alias):
    return alias.asname or alias.name.partition(".")[0]


def _shadowed_names(tree):
    top_level_imports = {
        id(node)
        for node in tree.body
        if isinstance(node, (ast.Import, ast.ImportFrom))
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(
            node.ctx, (ast.Store, ast.Del)
        ):
            yield node.id
        elif isinstance(node, ast.arg):
            yield node.arg
        elif isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            yield node.name
        elif (
            isinstance(node, (ast.Import, ast.ImportFrom))
            and id(node) not in top_level_imports
        ):
            yield from map(_local_name, node.names)
        elif (
            isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar))
            and node.name
        ):
            yield node.name


def _has_star_import(tree):
    return any(
        isinstance(node, ast.ImportFrom)
        and any(alias.name == "*" for alias in node.names)
        for node in ast.walk(tree)
    )


def _record_imports(node, imports, writes):
    module = node.module if isinstance(node, ast.ImportFrom) else None
    for alias in node.names:
        local = _local_name(alias)
        target = f"{module}.{alias.name}" if module else alias.name
        if local in imports:
            writes[local] += 1
        if isinstance(node, ast.ImportFrom) and node.level:
            writes[local] += 1
        elif module or alias.asname or "." not in alias.name:
            imports[local] = target


def _bound_values(tree):
    if _has_star_import(tree):
        return {}, {}
    writes = Counter(_shadowed_names(tree))
    constants, imports = {}, {}
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            _record_imports(node, imports, writes)
        elif isinstance(node, ast.Assign) and (
            value := _literal(node.value, {})
        ):
            for target in node.targets:
                if isinstance(target, ast.Name) and writes[target.id] == 1:
                    constants[target.id] = value
    return constants, {
        name: target for name, target in imports.items() if not writes[name]
    }


def _argument(call, name):
    if call.args:
        return call.args[0]
    return next(
        (item.value for item in call.keywords if item.arg == name), None
    )


def _qualified(written, imports):
    base, _, suffix = written.partition(".")
    imported = imports.get(base, "")
    return f"{imported}.{suffix}" if imported and suffix else imported


def _command(call, constants, imports):
    if any(keyword.arg == "shell" for keyword in call.keywords):
        return None
    command = _argument(call, "args")
    if not isinstance(command, (ast.Tuple, ast.List)) or not command.elts:
        return None
    executable, *args = command.elts
    python = _qualified(
        _name(executable), imports
    ) == "sys.executable" or _literal(executable, constants) in {
        "python",
        "python3",
        "python3.14",
    }
    if not python and _literal(executable, constants) != "node":
        return None
    arguments = tuple(_literal(item, constants) for item in args)
    if python:
        for index, argument in enumerate(arguments[:-1]):
            if argument == "-m":
                module = arguments[index + 1]
                return (
                    module
                    if module
                    and all(part.isidentifier() for part in module.split("."))
                    else None
                )
    return (
        arguments[0]
        if arguments and arguments[0] and not arguments[0].startswith("-")
        else None
    )


def _transport(call, written, constants, imports):
    qualified = _qualified(written, imports)
    if qualified.endswith(".JsonLineClient") and qualified.startswith(
        ("FEATURE_PROGRAMMATIC.runtime_contracts.", "runtime_contracts.")
    ):
        module = _literal(_argument(call, "module"), constants)
        return "ipc", module if module and all(
            part.isidentifier() for part in module.split(".")
        ) else None
    if qualified in {
        "subprocess.Popen",
        "subprocess.run",
        "subprocess.call",
        "subprocess.check_call",
        "subprocess.check_output",
    }:
        return "cli", _command(call, constants, imports)
    for library in ("httpx.", "httpx2.", "requests."):
        method = qualified.removeprefix(library).upper()
        if method in {
            "GET",
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
            "HEAD",
            "OPTIONS",
        }:
            url = _literal(_argument(call, "url"), constants)
            if url and url.startswith("/") and not url.startswith("//"):
                return "http", f"{method} {url.partition('?')[0]}"
            return "http", None
    return "in_process", None


class _Calls(ast.NodeVisitor):
    def __init__(self, module, units, bindings):
        self.source = module
        self.units = units
        self.constants, self.imports = bindings
        self.rows = []

    def visit_Call(self, node):
        name = _name(node.func) or "<computed>"
        transport, evidence = _transport(
            node, name, self.constants, self.imports
        )
        self.rows.append(
            (
                self.source,
                node.lineno,
                node.col_offset,
                node.end_lineno,
                node.end_col_offset,
                evidence or name,
                transport,
                evidence,
            )
        )
        self.generic_visit(node)

    def _definition(self, node):
        prior = self.source
        for field, value in ast.iter_fields(node):
            if field == "body":
                self.source = self.units.get(
                    (node.lineno, node.col_offset), prior
                )
            for child in value if isinstance(value, list) else (value,):
                if isinstance(child, ast.AST):
                    self.visit(child)
            self.source = prior

    visit_FunctionDef = _definition
    visit_AsyncFunctionDef = _definition
    visit_ClassDef = _definition


def python_call_sites(path, text, units):
    try:
        tree = ast.parse(text, filename=path)
    except SyntaxError, ValueError:
        return []
    visitor = _Calls(f"module:{path}", units, _bound_values(tree))
    visitor.visit(tree)
    return visitor.rows
