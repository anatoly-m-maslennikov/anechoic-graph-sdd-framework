"""Attach resolved callers that immediately test a fallback result for None."""

import ast
from collections import defaultdict

from ..source_inventory import source_inventory__shared as sources


def _owner(tree, line, column):
    if not any(
        isinstance(node, ast.Return)
        and (node.lineno, node.col_offset + 1) == (line, column)
        and (
            node.value is None
            or (
                isinstance(node.value, ast.Constant)
                and node.value.value is None
            )
        )
        for node in ast.walk(tree)
    ):
        return None
    functions = (
        node
        for node in ast.walk(tree)
        if isinstance(node, sources.encapsulation_bindings.FUNCTIONS)
        and node.lineno <= line <= node.end_lineno
    )
    return max(functions, key=lambda node: node.lineno, default=None)


def owners(tree, findings):
    targets = {}
    for row in findings:
        if (
            row["priority"] != "warning"
            or row["rule"] != "fallback_after_exception"
        ):
            continue
        if owner := _owner(tree, row["line"], row["column"]):
            key = row["path"], owner.lineno, owner.col_offset
            targets.setdefault(key, (owner.name, []))[1].append(row)
    return targets


def _guarded_result(statement, branch):
    match statement, branch:
        case (
            ast.Assign(
                targets=[ast.Name(id=assigned)], value=ast.Call() as call
            ),
            ast.If(
                test=ast.Compare(
                    left=ast.Name(id=tested),
                    ops=[ast.Is() | ast.IsNot()],
                    comparators=[ast.Constant(value=None)],
                )
            ),
        ) if assigned == tested:
            function = sources.encapsulation_bindings.dotted_name(call.func)
            if function:
                return (
                    function.rsplit(".", 1)[-1],
                    call.lineno,
                    call.col_offset,
                    branch,
                )
    return None


def _observation(branch):
    absent = (
        branch.body
        if isinstance(branch.test.ops[0], ast.Is)
        else branch.orelse
    )
    if absent and isinstance(absent[-1], ast.Return):
        value = absent[-1].value
        detail = (
            ast.unparse(value) if isinstance(value, ast.Name) else "a value"
        )
        return f"the resolved caller's None branch ends with return {detail}"
    if absent and isinstance(absent[-1], ast.Raise):
        return "the resolved caller's None branch ends with a raise"
    return "the resolved caller tests this result for None"


def _retained_input(branch):
    match branch.test:
        case ast.Compare(
            left=ast.Call(
                func=func, args=[ast.Name(id=input_name)], keywords=[]
            ) as call,
            ops=[ast.IsNot()],
            comparators=[ast.Constant(value=None)],
        ):
            pass
        case _:
            return None
    match branch.orelse:
        case [
            ast.Expr(
                value=ast.Call(
                    func=ast.Attribute(value=ast.Name(), attr="append"),
                    args=[ast.Name(id=retained)],
                    keywords=[],
                )
            )
        ] if retained == input_name:
            function = sources.encapsulation_bindings.dotted_name(func)
            if function:
                return function.rsplit(".", 1)[-1], call
    return None


def _import_aliases(tree):
    aliases = defaultdict(set)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for item in node.names:
                if item.asname:
                    aliases[item.asname].add(item.name)
    return aliases


def sites(path, tree):
    aliases = _import_aliases(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and (site := _retained_input(node)):
            leaf, call = site
            yield (
                (path, call.lineno, call.col_offset),
                node.lineno,
                "the resolved caller appends the original input on the None branch; verify delivery",
                {leaf} | aliases[leaf],
            )
        for _, field in ast.iter_fields(node):
            if isinstance(field, list):
                for statement, branch in zip(field, field[1:], strict=False):
                    if site := _guarded_result(statement, branch):
                        leaf, line, column, guarded = site
                        yield (
                            (path, line, column),
                            guarded.lineno,
                            _observation(guarded),
                            {leaf} | aliases[leaf],
                        )


def attach(targets, guards, resolve):
    if not targets:
        return
    names = {name for name, _ in targets.values()}
    selected = {
        key: (branch, observation)
        for key, branch, observation, call_names in guards
        if call_names & names
    }
    if not selected:
        return
    paths = sorted({path for path, *_ in (*selected, *targets)})
    rows, edges = resolve({"operation": "python_unit_sites", "paths": paths})
    units = {
        key: (module.removeprefix("module:"), line, column)
        for key, module, _, _, line, column in rows
    }
    by_site = defaultdict(set)
    for source, target, line, column in edges:
        if source in units and target in units:
            key = units[source][0], line, column
            if key in selected:
                by_site[key].add(target)
    for key, callees in sorted(by_site.items()):
        if len(callees) == 1:
            branch, observation = selected[key]
            _, rows = targets.get(units[next(iter(callees))], (None, ()))
            for row in rows:
                row.setdefault("consumers", []).append(
                    {
                        "path": key[0],
                        "line": branch,
                        "observation": observation,
                    }
                )
