"""Find Python constructs that can lose or replace a failure."""

import ast

from ..source_inventory import source_inventory__shared as sources
from .failure_cleanup import only_diagnostics
from . import explicit_outcomes
from . import failure_control_flow as flow


python = sources.encapsulation_bindings
_LOOPS = (ast.For, ast.AsyncFor, ast.While)
BROAD_EXCEPTIONS = {"builtins.BaseException", "builtins.Exception"}
_PARSE_ERRORS = BROAD_EXCEPTIONS | {
    "builtins.ValueError",
    "builtins.TypeError",
    "builtins.UnicodeError",
    "builtins.UnicodeDecodeError",
    "json.JSONDecodeError",
    "tomllib.TOMLDecodeError",
    "yaml.YAMLError",
}
_DECODERS = {
    "builtins.float",
    "builtins.int",
    "json.load",
    "json.loads",
    "shlex.shlex",
    "shlex.split",
    "tomllib.load",
    "tomllib.loads",
    "yaml.safe_load",
}
BUILTIN_NAMES = {
    name.removeprefix("builtins."): name
    for name in _DECODERS
    | _PARSE_ERRORS
    | {
        "builtins.OSError",
        "builtins.compile",
        "builtins.KeyboardInterrupt",
        "builtins.FileExistsError",
    }
    if name.startswith("builtins.")
}


def _final_exits(body, nested_loop=False):
    for node in body:
        if isinstance(node, ast.Return) or (
            isinstance(node, (ast.Break, ast.Continue)) and not nested_loop
        ):
            yield node
        if not isinstance(node, (*python.FUNCTIONS, ast.ClassDef, ast.Lambda)):
            yield from _final_exits(
                ast.iter_child_nodes(node),
                nested_loop or isinstance(node, _LOOPS),
            )


def _final_replacements(body):
    for node in body:
        if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
            yield node
        elif isinstance(node, ast.If):
            yield from _final_replacements(node.body)
            yield from _final_replacements(node.orelse)


def _literal_fallback(value):
    return (
        isinstance(value, ast.Constant)
        or (
            isinstance(value, (ast.List, ast.Tuple, ast.Set))
            and not value.elts
        )
        or isinstance(value, ast.Dict)
        and not value.keys
        or isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id in {"set", "dict", "list", "tuple"}
        and not (value.args or value.keywords)
    )


def _failure_scope(expression, qualify):
    if expression is None:
        return True, True
    types = (
        expression.elts if isinstance(expression, ast.Tuple) else [expression]
    )
    names = {qualify(item) for item in types}
    catches_all = bool(names & BROAD_EXCEPTIONS)
    mixed_io = "builtins.OSError" in names and len(types) > 1
    return catches_all or mixed_io, bool(names & _PARSE_ERRORS)


def _on_failure(try_body, handler, attempt, *, decodes, qualify):
    broad, catches_parse = _failure_scope(handler.type, qualify)
    only_action = len(handler.body) == 1
    last = handler.body[-1]
    if only_action and isinstance(last, ast.Pass):
        diagnostics = only_diagnostics(try_body, qualify)
        yield (
            handler,
            "empty_handler",
            "the protected calls only write diagnostics"
            if diagnostics
            else "the caught failure has no handler action",
            "warning" if broad and not diagnostics else "review",
        )
    if explicit_outcomes.http_refusal(last, qualify):
        return
    if explicit_outcomes.pure_alternative(attempt, handler, qualify):
        yield (
            last,
            "parser_alternative",
            "a distinct parser examines the same input; verify the admitted grammar",
            "review",
        )
        return
    repeated = flow.sole_call([last])
    if (
        attempt is not None
        and repeated is not None
        and ast.dump(repeated) == ast.dump(attempt)
    ):
        yield (
            last,
            "retry_after_exception",
            "the handler repeats a protected call expression",
            "warning",
        )
        return
    if flow.repeated_return(try_body, handler.body):
        yield (
            last,
            "retry_after_exception",
            "the handler returns another call with the same target expression",
            "warning",
        )
        return
    if not isinstance(last, ast.Return):
        return
    value = last.value
    absent = value is None or (
        isinstance(value, ast.Constant) and value.value is None
    )
    if absent or _literal_fallback(value):
        priority = (
            "warning"
            if only_action
            and ((broad and absent) or (decodes and catches_parse))
            else "review"
        )
        yield (
            last,
            "fallback_after_exception",
            "the handler returns a default or literal outcome",
            priority,
        )
    elif (
        attempt is not None
        and isinstance(value, ast.Call)
        and not any(item.arg in {"error", "errors"} for item in value.keywords)
    ):
        yield (
            last,
            "alternate_return_after_exception",
            "verify whether the alternate call reports the failure",
            "review",
        )


def try_findings(node, qualify):
    if node.finalbody:
        for exit_node in _final_exits(node.finalbody):
            yield (
                exit_node,
                "finally_masks_exception",
                "this exit can replace a pending exception",
                "warning",
            )
        for replacement in _final_replacements(node.finalbody):
            yield (
                replacement,
                "finally_masks_exception",
                "this new exception can replace a pending exception",
                "warning",
            )
    protected = tuple(python.scope_nodes(node.body))
    if not any(isinstance(item, (ast.Call, ast.Raise)) for item in protected):
        return
    decodes = any(
        isinstance(item, ast.Call) and qualify(item.func) in _DECODERS
        for item in protected
    )
    attempt = flow.sole_call(node.body)
    for handler in node.handlers:
        yield from _on_failure(
            node.body, handler, attempt, decodes=decodes, qualify=qualify
        )
        yield from flow.silent_exit(protected, handler, qualify)


def context_exit_findings(node):
    if node.name in {"__exit__", "__aexit__"}:
        for item in python.scope_nodes(node.body):
            if (
                isinstance(item, ast.Return)
                and isinstance(item.value, ast.Constant)
                and bool(item.value.value)
            ):
                yield (
                    item,
                    "exception_suppression",
                    "truthy context exit can suppress exceptions",
                    "warning",
                )
