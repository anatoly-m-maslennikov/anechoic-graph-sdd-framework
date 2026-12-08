"""Inventory hidden retries, fallback paths, and unobserved errors."""

import ast
from functools import partial
from subprocess import SubprocessError
import sys

from ..failure_delivery import failure_delivery__shared as delivery
from ..module_encapsulation import module_encapsulation__shared as scopes
from ..source_inventory import source_inventory__shared as sources
from . import (
    failure_cleanup,
    failure_signals,
    filesystem_outcomes,
    process_cleanup,
    library_failures,
)


python = sources.encapsulation_bindings


def _call_issues(node, qualify, parents, discarded, *, awaited=False):
    if isinstance(node, ast.Call):
        name = qualify(node.func)
        if name == "contextlib.suppress" and (node.args or node.keywords):
            broad = any(
                qualify(arg) in failure_signals.BROAD_EXCEPTIONS
                for arg in node.args
            )
            yield (
                node,
                "exception_suppression",
                "contextlib.suppress can consume an exception",
                "warning" if broad else "review",
            )
        elif issue := library_failures.classify(
            node, name, discarded=discarded, awaited=awaited
        ):
            rule, detail = issue
            cleanup = (
                failure_cleanup.gather_context(node, parents, qualify)
                if rule == "discarded_task_errors"
                else ""
            )
            yield (
                node,
                rule,
                cleanup or detail,
                "review" if cleanup else "warning",
            )
    elif isinstance(node, ast.Name | ast.Attribute):
        if qualify(node) == "tenacity.retry":
            yield (
                node,
                "library_retry",
                "the decorator can retry a failed call",
                "warning",
            )


def _try_findings(node, qualify, parents, aliases):
    if node.finalbody:
        yield from failure_signals.try_findings(node, qualify)
        return
    from_scope = parents.get(node)
    following, prior = _neighbors(node, from_scope)
    attempt = failure_signals.flow.sole_call(node.body)
    ancestors = prior[:]
    while from_scope is not None and not isinstance(
        from_scope, (*python.FUNCTIONS, ast.Module)
    ):
        parent = parents.get(from_scope)
        _, earlier = _neighbors(from_scope, parent)
        ancestors.extend(earlier)
        from_scope = parent
    for finding in failure_signals.try_findings(node, qualify):
        if not _explained(
            node,
            finding,
            attempt,
            (following, ancestors, prior),
            qualify,
            aliases,
        ):
            yield finding


def _neighbors(node, parent):
    for _, field in ast.iter_fields(parent) if parent is not None else ():
        if isinstance(field, list) and node in field:
            index = field.index(node)
            return next(iter(field[index + 1 : index + 2]), None), field[
                :index
            ]
    return None, []


def _explained(node, finding, attempt, context, qualify, aliases):
    location, rule, _, _ = finding
    following, ancestors, prior = context
    for handler in node.handlers:
        if location is not handler and location is not handler.body[-1]:
            continue
        if rule in {"empty_handler", "fallback_after_exception"}:
            return filesystem_outcomes.expected(
                handler, attempt, (following, ancestors), qualify, aliases
            )
        if rule == "retry_after_exception":
            return process_cleanup.escalates(
                handler, attempt, prior, qualify, aliases
            )
    return False


def _scope_findings(scope, imports, nested_imports, parents):
    qualify = partial(
        library_failures.qualified, aliases=scope.aliases, imports=imports
    )
    discarded = {
        node.value.value if isinstance(node.value, ast.Await) else node.value
        for node in scope.nodes
        if isinstance(node, ast.Expr)
    }
    awaited = {
        node.value for node in scope.nodes if isinstance(node, ast.Await)
    }
    for node in scope.nodes:
        if isinstance(node, (ast.Try, ast.TryStar)):
            yield from _try_findings(node, qualify, parents, scope.aliases)
        elif isinstance(node, ast.Call):
            yield from _call_issues(
                node,
                qualify,
                parents,
                node in discarded,
                awaited=node in awaited,
            )
        elif isinstance(node, (*python.FUNCTIONS, ast.ClassDef)):
            for decorator in node.decorator_list:
                yield from _call_issues(decorator, qualify, parents, False)
            yield from _nested_findings(node, nested_imports, parents)


def _nested_findings(node, inherited, parents):
    function = isinstance(node, python.FUNCTIONS)
    scope = scopes.Scope(node.body, node.args if function else None)
    imports = scopes.visible_imports(
        scope, library_failures.import_bindings(scope.nodes), inherited
    )
    if function:
        yield from failure_signals.context_exit_findings(node)
    yield from _scope_findings(
        scope, imports, imports if function else inherited, parents
    )


def source_findings(tree):
    parents = {
        child: node
        for node in ast.walk(tree)
        for child in ast.iter_child_nodes(node)
    }
    scope = scopes.Scope(tree.body, module=True)
    imports = scopes.visible_imports(
        scope,
        library_failures.import_bindings(scope.nodes),
        {
            name: target
            for name, target in failure_signals.BUILTIN_NAMES.items()
            if name not in scope.import_conflicts
        },
    )
    findings = sorted(
        {
            (node.lineno, node.col_offset + 1, rule, detail, priority)
            for node, rule, detail, priority in _scope_findings(
                scope, imports, imports, parents
            )
        }
    )
    return delivery.exception_notes.refine(tree, findings, parents)


def scan(root, resolve=None):
    files, findings = 0, []
    targets, guards = {}, []
    for path in sources.python_paths(root):
        if path.name.startswith("test_") or any(
            part.endswith("__tests") for part in path.parts
        ):
            continue
        files += 1
        tree = sources.parse_python(root, path)
        scoped = [
            {
                "path": path.as_posix(),
                "line": line,
                "column": column,
                "rule": rule,
                "message": detail,
                "priority": priority,
            }
            for line, column, rule, detail, priority in source_findings(tree)
        ]
        findings.extend(scoped)
        if resolve is not None:
            targets.update(delivery.fallback_consumers.owners(tree, scoped))
            guards.extend(
                delivery.fallback_consumers.sites(path.as_posix(), tree)
            )
        delivery.process_exit.evidence(tree, scoped)
    if resolve is not None:
        delivery.fallback_consumers.attach(targets, guards, resolve)
    return files, findings


def check(root, _config_path, resolve):
    try:
        files, findings = scan(root.resolve(), resolve)
    except (OSError, ValueError, SyntaxError, SubprocessError) as error:
        print(f"Static hidden failures failed: {error}", file=sys.stderr)
        return 2
    for row in findings:
        stream = sys.stderr if row["priority"] == "warning" else sys.stdout
        print(
            f"{row['path']}:{row['line']}:{row['column']}: [{row['priority']} {row['rule']}] {row['message']}",
            file=stream,
        )
        for observation in delivery.observations(row):
            print(f"  {observation}", file=stream)
    warnings = sum(row["priority"] == "warning" for row in findings)
    print(
        f"Static hidden failures: {files} Python files, {warnings} warnings, "
        f"{len(findings) - warnings} review candidates"
    )
    return int(bool(findings))
