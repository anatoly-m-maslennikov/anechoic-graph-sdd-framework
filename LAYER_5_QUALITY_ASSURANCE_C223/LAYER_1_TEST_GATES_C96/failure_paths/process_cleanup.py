"""Recognize escalation on the same locally created subprocess."""

import ast

from .failure_control_flow import sole_call


def _method(call, receiver, methods):
    return (
        call is not None
        and isinstance(call.func, ast.Attribute)
        and call.func.attr in methods
        and isinstance(call.func.value, ast.Name)
        and call.func.value.id == receiver
    )


def _local_child(statement, receiver, qualify, aliases):
    match statement:
        case ast.Assign(
            targets=[ast.Name(id=name)], value=ast.Call() as child
        ):
            return (
                name == receiver
                and aliases.get(receiver) is child
                and qualify(child.func) == "subprocess.Popen"
            )
    return False


def _wait_arguments(call):
    if len(call.args) > 1:
        return False
    if any(not isinstance(arg, ast.Constant) for arg in call.args):
        return False
    return all(
        item.arg == "timeout"
        and isinstance(item.value, (ast.Name, ast.Constant))
        for item in call.keywords
    )


def escalates(handler, attempt, prior, qualify, aliases):
    if qualify(handler.type) != "subprocess.TimeoutExpired":
        return False
    match attempt:
        case ast.Call(
            func=ast.Attribute(value=ast.Name(id=receiver), attr="wait")
        ):
            pass
        case _:
            return False
    if not prior or not _local_child(prior[-1], receiver, qualify, aliases):
        return False
    if not _wait_arguments(attempt):
        return False
    match handler.body:
        case [ast.Expr(value=ast.Call() as signal), final]:
            wait = sole_call([final])
            return (
                _method(signal, receiver, {"kill", "terminate"})
                and not (signal.args or signal.keywords)
                and _method(wait, receiver, {"wait"})
                and _wait_arguments(wait)
            )
    return False
