"""Find failure paths that need additional caller or effect evidence."""

import ast

from ..source_inventory import source_inventory__shared as sources


def sole_call(body):
    if len(body) != 1:
        return None
    statement = body[0]
    if isinstance(
        statement, (ast.Expr, ast.Return, ast.Assign, ast.AnnAssign)
    ):
        return _call(statement.value)
    return None


def _call(value):
    if isinstance(value, ast.Await):
        value = value.value
    return value if isinstance(value, ast.Call) else None


def _returned_call(statement):
    if not isinstance(statement, ast.Return):
        return None
    value = statement.value
    if isinstance(value, ast.Tuple) and value.elts:
        value = value.elts[0]
    return _call(value)


def _target(call):
    if (
        call
        and call.args
        and isinstance(call.args[0], (ast.Name, ast.Attribute))
    ):
        return ast.dump(call.func), ast.dump(call.args[0])
    return None


def _assigned_return(body):
    match body[-2:]:
        case [
            ast.Assign(targets=[ast.Name(id=assigned)], value=value),
            ast.Return(value=ast.Name(id=returned)),
        ] if assigned == returned:
            return _call(value)
    return None


def repeated_return(body, handler):
    repeated = _returned_call(handler[-1]) or _assigned_return(handler)
    if target := _target(repeated):
        if _target(_assigned_return(body)) == target:
            return True
        for node in sources.encapsulation_bindings.scope_nodes(body):
            if _target(_returned_call(node)) == target:
                return True
    return False


def _interrupted_result(statement):
    if not isinstance(statement, (ast.Assign, ast.AnnAssign, ast.Return)):
        return False
    value = statement.value
    if not isinstance(value, ast.Dict) or any(
        key is None for key in value.keys
    ):
        return False
    fields = {
        key.value: item
        for key, item in zip(value.keys, value.values, strict=True)
        if isinstance(key, ast.Constant) and isinstance(key.value, str)
    }
    outcome = fields.get("outcome")
    return (
        isinstance(outcome, ast.Constant)
        and outcome.value == "failed"
        and not fields.keys() & {"effects", "effect_state", "effects_state"}
    )


def silent_exit(protected, handler, qualify):
    if len(handler.body) != 1:
        return
    statement = handler.body[0]
    if isinstance(statement, ast.Continue) and any(
        isinstance(node, ast.Call) and qualify(node.func) == "builtins.compile"
        for node in protected
    ):
        yield (
            handler,
            "skipped_compilation_failure",
            "the handler skips failed Python compilation without a diagnostic",
            "warning",
        )
    if qualify(handler.type) == "builtins.KeyboardInterrupt" and (
        _interrupted_result(statement)
    ):
        yield (
            handler,
            "interrupted_effects",
            "verify whether the interrupted operation left unreported effects",
            "review",
        )
