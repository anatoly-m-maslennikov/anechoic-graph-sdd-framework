"""Recognize cleanup evidence without assuming task errors are harmless."""

import ast


def only_diagnostics(body, qualify):
    return all(
        isinstance(statement, ast.Expr)
        and isinstance(statement.value, ast.Call)
        and qualify(statement.value.func)
        in {"sys.stderr.write", "sys.stderr.flush"}
        and not statement.value.keywords
        and all(
            isinstance(arg, (ast.Name, ast.Constant))
            for arg in statement.value.args
        )
        for statement in body
    )


def _cancels(statement, target):
    match statement:
        case ast.If(
            test=ast.UnaryOp(
                op=ast.Not(),
                operand=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=name), attr="done"),
                    args=[],
                    keywords=[],
                ),
            ),
            body=[action],
            orelse=[],
        ) if name == target:
            statement = action
    return (
        isinstance(statement, ast.Expr)
        and isinstance(statement.value, ast.Call)
        and isinstance(statement.value.func, ast.Attribute)
        and statement.value.func.attr == "cancel"
        and isinstance(statement.value.func.value, ast.Name)
        and statement.value.func.value.id == target
        and not (statement.value.args or statement.value.keywords)
    )


def _cancelled_collection(statement, node, parents):
    guard = parents.get(statement)
    if not isinstance(guard, ast.If) or guard.body != [statement]:
        return False
    if not isinstance(guard.test, ast.Name) or len(node.args) != 1:
        return False
    arg = node.args[0]
    if not isinstance(arg, ast.Starred) or not isinstance(arg.value, ast.Name):
        return False
    suite = getattr(parents.get(guard), "body", ())
    if guard not in suite or (index := suite.index(guard)) == 0:
        return False
    loop = suite[index - 1]
    return (
        isinstance(loop, ast.For)
        and isinstance(loop.iter, ast.Name)
        and loop.iter.id == guard.test.id == arg.value.id
        and isinstance(loop.target, ast.Name)
        and len(loop.body) == 1
        and _cancels(loop.body[0], loop.target.id)
    )


def gather_context(call, parents, qualify):
    awaited = parents.get(call)
    statement = parents.get(awaited)
    if not isinstance(awaited, ast.Await) or not isinstance(
        statement, ast.Expr
    ):
        return ""
    handler = parents.get(statement)
    if (
        isinstance(handler, ast.ExceptHandler)
        and qualify(handler.type) == "asyncio.CancelledError"
        and handler.body[0] == statement
        and len(handler.body) == 2
        and isinstance(handler.body[1], ast.Raise)
        and handler.body[1].exc is None
    ):
        return (
            "caller cancellation is re-raised; task results still need review"
        )
    if _cancelled_collection(statement, call, parents):
        return "the same collection is cancelled before the join; task results still need review"
    return ""
