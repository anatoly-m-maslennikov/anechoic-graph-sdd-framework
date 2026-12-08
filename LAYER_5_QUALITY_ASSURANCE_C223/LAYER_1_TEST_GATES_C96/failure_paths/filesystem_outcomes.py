"""Resolve expected empty-directory and exclusive creation outcomes."""

import ast

from .failure_control_flow import sole_call


def _bare_raise(statement):
    return isinstance(statement, ast.Raise) and statement.exc is None


def _nonempty(handler, qualify):
    if qualify(handler.type) != "builtins.OSError" or not handler.name:
        return False
    match handler.body:
        case [
            ast.If(
                test=ast.Compare(
                    left=ast.Attribute(value=ast.Name(id=name), attr="errno"),
                    ops=[ast.NotEq()],
                    comparators=[code],
                ),
                body=[failure],
                orelse=[],
            ),
            ast.Return(value=ast.Constant(value=0)),
        ] if name == handler.name:
            return _bare_raise(failure) and qualify(code) == "errno.ENOTEMPTY"
    return False


def _directory_flags(value, qualify):
    if isinstance(value, ast.BinOp) and isinstance(value.op, ast.BitOr):
        return _directory_flags(value.left, qualify) | _directory_flags(
            value.right, qualify
        )
    return {qualify(value)}


def _directory_arg(call):
    if call.args and len(call.args) <= 2:
        return call.args[0], next(
            (kw.value for kw in call.keywords if kw.arg == "dir_fd"), None
        )
    return None, None


def _same_directory(mkdir, opened):
    original = _directory_arg(mkdir)
    verified = _directory_arg(opened)
    return all(
        isinstance(arg, (ast.Name, ast.Constant))
        for arg in (*original, *verified)
    ) and tuple(map(ast.dump, original)) == tuple(map(ast.dump, verified))


def _flag_value(value, ancestors, aliases):
    if isinstance(value, ast.Name):
        resolved = aliases.get(value.id)
        if any(
            isinstance(statement, ast.Assign) and statement.value is resolved
            for statement in ancestors
        ):
            return resolved
    return value


def _opens_existing(attempt, following, ancestors, qualify, aliases):
    opened = sole_call([following])
    if opened is None or qualify(opened.func) != "os.open":
        return False
    if len(opened.args) != 2 or not _same_directory(attempt, opened):
        return False
    if any(kw.arg not in {"dir_fd", "mode"} for kw in attempt.keywords):
        return False
    if any(kw.arg != "dir_fd" for kw in opened.keywords):
        return False
    flags = _flag_value(opened.args[1], ancestors, aliases)
    return {"os.O_DIRECTORY", "os.O_NOFOLLOW"} <= _directory_flags(
        flags, qualify
    )


def expected(handler, attempt, neighborhood, qualify, aliases):
    """Allow the exact filesystem condition with prior or next-step evidence."""
    if attempt is None or not isinstance(
        handler.type, (ast.Attribute, ast.Name)
    ):
        return False
    target = qualify(attempt.func)
    if target == "os.rmdir":
        return _nonempty(handler, qualify)
    if (
        target != "os.mkdir"
        or qualify(handler.type) != "builtins.FileExistsError"
    ):
        return False
    match handler.body, neighborhood:
        case [ast.Pass()], (following, ancestors):
            return _opens_existing(
                attempt, following, ancestors, qualify, aliases
            )
    return False
