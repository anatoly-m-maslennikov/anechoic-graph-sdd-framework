"""Recognize explicit Python timeout expressions."""

import ast

from .source_inventory__shared import ROOT


_POSITIONAL_TIMEOUTS = {
    "asyncio.timeout": 0,
    "asyncio.timeout_at": 0,
    "asyncio.wait_for": 1,
    "select.select": 3,
    "signal.alarm": 0,
    "signal.setitimer": 1,
    "socket.create_connection": 1,
    "socket.setdefaulttimeout": 0,
    "urllib.request.urlopen": 2,
}
_CLOCKS = {"time.monotonic", "time.perf_counter", "monotonic", "perf_counter"}
_DURATION_NAMES = (
    "timeout",
    "deadline",
    "time_limit",
    "max_wait",
    "_timeout_seconds",
    "_deadline_seconds",
)


def _runtime_timeout_keys():
    source = (
        ROOT
        / "LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7/_timeout_settings.py"
    )
    model = next(
        node
        for node in ast.parse(source.read_text(encoding="utf-8")).body
        if isinstance(node, ast.ClassDef) and node.name == "TimeoutSettings"
    )
    return {
        field.target.id.removesuffix("_seconds")
        for field in model.body
        if isinstance(field, ast.AnnAssign)
        and isinstance(field.target, ast.Name)
        and field.target.id.endswith("_seconds")
    }


_TIMEOUT_KEYS = _runtime_timeout_keys()


def _timeout_name(name):
    return name.startswith("timeout_") or name.endswith(_DURATION_NAMES)


def _imports(tree):
    imports = {
        alias.asname or alias.name: f"{node.module}.{alias.name}"
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module and not node.level
        for alias in node.names
    }
    imports.update(
        (alias.asname, alias.name)
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
        if alias.asname is not None
    )
    return imports


def _number(node):
    if isinstance(node, ast.Constant):
        return type(node.value) in (int, float)
    if isinstance(node, ast.UnaryOp):
        return _number(node.operand)
    if isinstance(node, ast.BinOp):
        return _number(node.left) and _number(node.right)
    return False


def _time_limit_arguments(call, imports):
    written = ast.unparse(call.func)
    first, dot, suffix = written.partition(".")
    api = imports.get(first, first) + dot + suffix
    name = api.rsplit(".", 1)[-1]
    if name in {"changes", "BaseObserver"}:
        return
    if name in {"runtime_timeout", "runtime_deadline"} and call.args:
        key = call.args[0]
        if isinstance(key, ast.Constant) and key.value not in _TIMEOUT_KEYS:
            yield key, f"unknown runtime timeout key {key.value!r}"
    cli_timeout = name == "add_argument" and any(
        isinstance(arg, ast.Constant)
        and isinstance(arg.value, str)
        and arg.value.startswith("--")
        and _timeout_name(arg.value[2:].replace("-", "_"))
        for arg in call.args
    )
    for item in call.keywords:
        phase = name == "Timeout" and item.arg in {
            "connect",
            "read",
            "write",
            "pool",
        }
        if (
            item.arg
            and (
                phase
                or _timeout_name(item.arg)
                or (cli_timeout and item.arg == "default")
            )
            and _number(item.value)
        ):
            yield item.value, f"{written} {item.arg}"
    index = (
        0 if name in {"join", "settimeout"} else _POSITIONAL_TIMEOUTS.get(api)
    )
    if index is None or len(call.args) <= index:
        return
    duration = call.args[index]
    if (
        api == "signal.alarm"
        and isinstance(duration, ast.Constant)
        and duration.value == 0
    ):
        return
    if _number(duration):
        yield duration, f"{written} argument"


def _assigned_limit(node):
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    value = node.value
    if value is None:
        return
    for target in targets:
        name = ast.unparse(target).rsplit(".", 1)[-1]
        if not _timeout_name(name.casefold()):
            continue
        if _number(value):
            yield value, name
        if isinstance(value, ast.BinOp):
            yield from _clock_limit(value)


def _clock_limit(node):
    if not isinstance(node.op, ast.Add):
        return
    for clock, duration in ((node.left, node.right), (node.right, node.left)):
        if (
            isinstance(clock, ast.Call)
            and ast.unparse(clock.func) in _CLOCKS
            and _number(duration)
        ):
            yield duration, "computed deadline"


def _default_limits(arguments):
    positional = [*arguments.posonlyargs, *arguments.args]
    defaults = zip(
        positional[len(positional) - len(arguments.defaults) :],
        arguments.defaults,
    )
    for argument, value in (
        *defaults,
        *zip(arguments.kwonlyargs, arguments.kw_defaults),
    ):
        if _timeout_name(argument.arg) and _number(value):
            yield value, argument.arg


def _dict_limits(node):
    for key, value in zip(node.keys, node.values, strict=True):
        if (
            isinstance(key, ast.Constant)
            and isinstance(key.value, str)
            and _timeout_name(key.value)
            and _number(value)
        ):
            yield value, key.value


def _violations(tree):
    imports = _imports(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            yield from _time_limit_arguments(node, imports)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            yield from _assigned_limit(node)
        elif isinstance(node, ast.Dict):
            yield from _dict_limits(node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield from _default_limits(node.args)
