"""Distinguish rejected optional note entries from operation results."""

import ast
from collections import Counter, defaultdict

from ..source_inventory import source_inventory__shared as sources


python = sources.encapsulation_bindings


def _note_entry(call, parents):
    if not isinstance(call, ast.Call):
        return None
    binding = parents.get(call)
    if not isinstance(binding, ast.NamedExpr) or binding.value is not call:
        return None
    condition = parents.get(binding)
    if not isinstance(condition, ast.comprehension) or condition.ifs != [
        binding
    ]:
        return None
    collection = parents.get(condition)
    if (
        not isinstance(collection, ast.ListComp)
        or not isinstance(collection.elt, ast.Name)
        or collection.elt.id != binding.target.id
    ):
        return None
    value = parents.get(collection)
    if isinstance(value, ast.Subscript) and isinstance(value.slice, ast.Slice):
        collection, value = value, parents.get(value)
    match value:
        case ast.Assign(
            targets=[
                ast.Subscript(
                    value=ast.Name(id=record), slice=ast.Constant(value=key)
                )
            ],
        ) if value.value is collection and isinstance(key, str):
            return value, record, key
    return None


def _scope(node, parents):
    while node in parents:
        node = parents[node]
        if isinstance(node, (*python.FUNCTIONS, ast.ClassDef, ast.Lambda)):
            return node
    return None


def _note_call(use, parents, json_modules):
    encoder = parents.get(use)
    if (
        not isinstance(encoder, ast.Call)
        or encoder.args != [use]
        or not isinstance(encoder.func, ast.Attribute)
        or encoder.func.attr != "dumps"
        or not isinstance(encoder.func.value, ast.Name)
        or encoder.func.value.id not in json_modules
    ):
        return None
    payload = parents.get(encoder)
    if isinstance(payload, ast.BinOp) and isinstance(payload.op, ast.Add):
        if (
            not isinstance(payload.left, ast.Constant)
            or payload.right is not encoder
        ):
            return None
        encoder, payload = payload, parents.get(payload)
    if (
        isinstance(payload, ast.Call)
        and isinstance(payload.func, ast.Attribute)
        and payload.func.attr == "add_note"
        and payload.args[-1:] == [encoder]
        and not payload.keywords
        and isinstance(parents.get(payload), ast.Expr)
    ):
        return payload
    return None


def _record_use(use, entry_key, parents, json_modules):
    parent = parents.get(use)
    match parent:
        case ast.Assign(targets=[target], value=ast.Dict()) if target is use:
            return "init", parent
        case ast.Subscript(value=value, ctx=ast.Store()) if value is use:
            return "write", parent
        case ast.Compare(
            left=ast.Constant(value=key),
            ops=[ast.In() | ast.NotIn()],
            comparators=[value],
        ) if value is use and isinstance(key, str) and key != entry_key:
            return "other_field", parent
    return "note", _note_call(use, parents, json_modules)


def _proven_reraise(init, entry, note, parents):
    attempt = parents.get(init)
    handler = parents.get(attempt)
    match attempt, handler, note:
        case (
            ast.Try(
                body=body,
                handlers=[
                    ast.ExceptHandler(
                        type=ast.Name(id="BaseException"), body=[ast.Pass()]
                    ) as secondary
                ],
                orelse=[],
                finalbody=[],
            ),
            ast.ExceptHandler(name=primary, body=[guard, ast.Raise(exc=None)]),
            ast.Call(
                func=ast.Attribute(value=ast.Name(id="BaseException")),
                args=[ast.Name(id=receiver), _],
            ),
        ):
            if (
                primary == receiver
                and guard is attempt
                and body == [init, entry, parents[note]]
            ):
                return secondary
    return False


def _entry_evidence(call, parents, json_modules):
    if not (entry := _note_entry(call, parents)):
        return None
    statement, name, key = entry
    owner = _scope(statement, parents)
    if not isinstance(owner, python.FUNCTIONS):
        return None
    uses = defaultdict(list)
    for use in ast.walk(owner):
        if isinstance(use, ast.Name) and use.id == name:
            kind, node = _record_use(use, key, parents, json_modules)
            if node is None:
                return None
            uses[kind].append(node)
    if len(uses["init"]) != 1 or len(uses["note"]) != 1:
        return None
    return _proven_reraise(
        uses["init"][0], statement, uses["note"][0], parents
    )


def _decoder_owner(node, parents, json_modules):
    handler = parents.get(node)
    attempt = parents.get(handler)
    match handler, attempt:
        case ast.ExceptHandler(body=[returned]), ast.Try(body=[decode]) if (
            returned is node
        ):
            if isinstance(decode, (ast.Assign, ast.Return)):
                match decode.value:
                    case ast.Call(
                        func=ast.Attribute(
                            value=ast.Name(id=module), attr="loads"
                        )
                    ) if module in json_modules:
                        return _scope(node, parents)
    return None


def refine(tree, rows, parents):
    if not any(
        rule == "fallback_after_exception" and priority == "warning"
        for _, _, rule, _, priority in rows
    ):
        return rows
    nodes = tuple(ast.walk(tree))
    bindings = Counter(
        name
        for node in nodes
        for name in (
            (node.arg,)
            if isinstance(node, ast.arg)
            else python.bound_names(node)
        )
    )
    if bindings["*"]:
        return rows
    json_modules = {
        alias.asname or alias.name
        for node in tree.body
        if isinstance(node, ast.Import)
        for alias in node.names
        if alias.name == "json" and bindings[alias.asname or alias.name] == 1
    }
    returns = {
        (node.lineno, node.col_offset + 1): node
        for node in nodes
        if isinstance(node, ast.Return)
        and isinstance(node.value, ast.Constant)
        and node.value.value is None
    }
    candidates = {}
    for index, (line, column, rule, _, priority) in enumerate(rows):
        if rule == "fallback_after_exception" and priority == "warning":
            owner = _decoder_owner(
                returns.get((line, column)), parents, json_modules
            )
            if isinstance(owner, ast.FunctionDef):
                candidates[index] = owner
    keep, guards = [], set()
    for index, row in enumerate(rows):
        owner = candidates.get(index)
        evidence = _note_uses(owner, nodes, parents, bindings, json_modules)
        if not evidence:
            keep.append(row)
        elif _local_reraise(owner, evidence, parents, bindings):
            guards.update(
                (node.lineno, node.col_offset + 1) for node in evidence
            )
        else:
            keep.append(
                (
                    *row[:3],
                    "the rejected value only feeds an exception note; primary failure delivery is unverified",
                    "review",
                )
            )
    return [
        row
        for row in keep
        if row[2] != "empty_handler" or row[:2] not in guards
    ]


def _note_uses(owner, nodes, parents, bindings, json_modules):
    if owner is None or owner.decorator_list or bindings[owner.name] != 1:
        return []
    sites = [
        node
        for node in nodes
        if isinstance(node, ast.Name) and node.id == owner.name
    ]
    evidence = []
    for site in sites:
        call = parents.get(site)
        if not isinstance(call, ast.Call) or call.func is not site:
            return []
        if (result := _entry_evidence(call, parents, json_modules)) is None:
            return []
        evidence.append(result)
    return evidence


def _local_reraise(owner, evidence, parents, bindings):
    return (
        not bindings["BaseException"]
        and isinstance(parents.get(owner), python.FUNCTIONS)
        and all(evidence)
    )
