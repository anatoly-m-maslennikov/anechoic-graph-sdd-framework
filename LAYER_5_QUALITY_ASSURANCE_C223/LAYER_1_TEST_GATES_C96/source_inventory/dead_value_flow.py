"""Local data-flow checks."""

import ast
from collections import Counter

from .dead_computations import ExpressionProof


FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPES = (*FUNCTIONS, ast.ClassDef, ast.Lambda)
REFLECTION = {"locals", "vars", "globals", "eval", "exec", "dir"}
FRAME_ACCESS = {"_getframe", "currentframe", "f_locals"}


def walk(node):
    yield node
    if isinstance(node, SCOPES):
        return
    for child in ast.iter_child_nodes(node):
        yield from walk(child)


def assignment(node):
    if isinstance(node, ast.Assign) and len(node.targets) == 1:
        return node.targets[0], node.value
    if isinstance(node, ast.AnnAssign) and node.value is not None:
        return node.target, node.value
    return None, None


def statements(nodes, body):
    yield body
    for node in nodes:
        if isinstance(node, SCOPES):
            continue
        for _, field in ast.iter_fields(node):
            if isinstance(field, list) and any(
                isinstance(item, ast.stmt) for item in field
            ):
                yield field


def dead_overwrites(nodes, body, local, unread):
    eligible = local - unread
    for block in statements(nodes, body):
        for statement, following in zip(block, block[1:], strict=False):
            name, _ = assignment(statement)
            overwrite, value = assignment(following)
            if (
                isinstance(name, ast.Name)
                and isinstance(overwrite, ast.Name)
                and name.id == overwrite.id
                and name.id in eligible
                and isinstance(value, ast.Constant)
            ):
                yield (
                    statement,
                    "overwritten-value",
                    f"{name.id} is overwritten unread on line {following.lineno}",
                )


def alternate_bindings(nodes):
    for node in nodes:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            yield from (
                alias.asname or alias.name.split(".")[0]
                for alias in node.names
            )
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            yield node.name
        elif isinstance(node, ast.MatchMapping):
            yield node.rest


def write_only_slots(nodes, body, local, names):
    for statement in body:
        target, value = assignment(statement)
        if (
            not isinstance(target, ast.Name)
            or target.id not in local
            or not isinstance(value, ast.Dict)
            or value.keys
        ):
            continue
        writes = [
            item
            for candidate in nodes
            for item, _ in (assignment(candidate),)
            if isinstance(item, ast.Subscript)
            and isinstance(item.value, ast.Name)
            and item.value.id == target.id
            and isinstance(item.slice, ast.Constant)
            and isinstance(item.slice.value, str)
        ]
        if writes and set(names[target.id]) == {
            target,
            *(item.value for item in writes),
        }:
            keys = sorted({item.slice.value for item in writes})
            yield (
                writes[0],
                "write-only-local-state",
                f"{target.id} writes {keys} without any read",
            )


def unused_values(nodes, unread, counts, proof):
    seen = set()
    for item in nodes:
        target, value = assignment(item)
        if isinstance(target, ast.Name) and target.id in unread:
            if proof.inert(value, item.lineno):
                yield (
                    item,
                    "dead-computation",
                    f"unused result assigned to {target.id}",
                )
            elif target.id not in seen:
                yield (
                    item,
                    "unused-local-value",
                    f"{target.id} is assigned and never read",
                )
            seen.add(target.id)
        if (
            isinstance(item, FUNCTIONS)
            and not item.decorator_list
            and item.name in unread
            and counts[item.name] == 1
        ):
            yield (
                item,
                "unused-local-function",
                f"{item.name} has no lexical use",
            )
        if (
            isinstance(item, ast.Expr)
            and not isinstance(item.value, ast.Constant)
            and proof.inert(item.value, item.lineno)
        ):
            yield item, "dead-computation", "unused expression result"


def flow(node, local, unread, builtins):
    nodes = [item for statement in node.body for item in walk(statement)]
    if any(
        (isinstance(item, ast.Name) and item.id in REFLECTION)
        or (isinstance(item, ast.Attribute) and item.attr in FRAME_ACCESS)
        for item in nodes
    ):
        return
    names = {}
    for item in nodes:
        if isinstance(item, ast.Name):
            names.setdefault(item.id, []).append(item)
    counts = Counter(
        item.id
        for item in nodes
        if isinstance(item, ast.Name)
        and isinstance(item.ctx, (ast.Store, ast.Del))
    )
    counts.update(item.name for item in nodes if isinstance(item, SCOPES[:-1]))
    counts.update(alternate_bindings(nodes))
    proof = ExpressionProof(node.body, local, counts, builtins - counts.keys())
    yield from unused_values(nodes, unread, counts, proof)
    for site, rule, message in dead_overwrites(
        nodes, node.body, local, unread
    ):
        if proof.inert(assignment(site)[1], site.lineno):
            rule = "dead-computation"
        yield site, rule, message
    yield from write_only_slots(nodes, node.body, local, names)
