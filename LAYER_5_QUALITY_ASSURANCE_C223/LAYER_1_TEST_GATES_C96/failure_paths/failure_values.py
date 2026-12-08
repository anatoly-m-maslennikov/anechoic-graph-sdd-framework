"""Model the identity checks used for declared failure and absence results."""

import ast
from dataclasses import replace
from ..failure_delivery import failure_delivery__shared as delivery


ANY = frozenset({"none", "false", "nonzero_exit", "other"})


def literal(value):
    if value is None:
        return "none"
    if delivery.process_exit.failure_status(value):
        return "nonzero_exit"
    return "false" if value is False else "other"


def identity_test(node):
    match node:
        case ast.Compare(
            left=ast.Name(id=name),
            ops=[(ast.Is() | ast.IsNot()) as operator],
            comparators=[ast.Constant(value=value)],
        ) if value is None or value is False:
            return name, literal(value), isinstance(operator, ast.Is)
    return None


def split(state, tested):
    name, member, positive = tested
    values = state.read(name)
    equal, different = values & {member}, values - {member}
    then_values, else_values = (
        (equal, different) if positive else (different, equal)
    )
    return (
        state.bind(name, then_values) if then_values else None,
        state.bind(name, else_values) if else_values else None,
    )


def callee_state(caller, unit, call, place):
    state = replace(caller, bindings=(), returned=ANY)
    arguments = unit.node.args
    positional = (*arguments.posonlyargs, *arguments.args)
    keyword_names = {
        item.arg for item in (*arguments.args, *arguments.kwonlyargs)
    }
    supplied = [
        *zip((item.arg for item in positional), call.args, strict=False)
    ]
    supplied.extend((item.arg, item.value) for item in call.keywords)
    supported = (
        unit.name == unit.node.name
        and len(call.args) <= len(positional)
        and all(item.arg in keyword_names for item in call.keywords)
        and all(
            isinstance(value, (ast.Constant, ast.Name))
            for _, value in supplied
        )
    )
    if supported:
        for name, value in supplied:
            values = (
                caller.read(value.id)
                if isinstance(value, ast.Name)
                else frozenset({literal(value.value)})
            )
            state = state.bind(name, values)
    elif supplied or call.args or call.keywords:
        state = state.step(
            f"{place} unresolved call arguments", uncertain=True
        )
    return state


def returned_outcomes(operation, place, state):
    failure, absence = operation.failure_result, operation.absence_result
    success = ANY - {failure, absence}
    outcomes = [
        replace(
            state,
            value=success,
            committed=state.committed or operation.commits,
        )
    ]
    if absence:
        outcomes.append(
            state.step(f"{place} expected absence", value=frozenset({absence}))
        )
    if failure:
        failed = state.fail(
            f"{place} returns a failure result", kind="continue"
        )
        outcomes.append(replace(failed, value=frozenset({failure})))
    return outcomes
