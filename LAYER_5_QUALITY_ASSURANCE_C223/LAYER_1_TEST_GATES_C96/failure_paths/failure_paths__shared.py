"""Run declared failure rules through the static test gate."""

from subprocess import SubprocessError
import sys
import tomllib
from pathlib import Path

from ..failure_delivery import failure_delivery__shared as delivery
from ..resource_obligations import resource_obligations__shared as graph
from ..source_inventory import source_inventory__shared as sources
from .failure_check import Check, verdict
from .path_evidence import project
from .failure_model import Entry


def _checker(root, entry, units):
    wired = True
    if entry.delivery == "process_exit":
        unit = units.by_key[units.key(entry.entry)]
        tree = sources.parse_python(root, Path(unit.path))
        wired = unit.node.lineno in delivery.process_exit.entries(tree)
    return Check(entry, units, process_wired=wired)


def scan(root, declarations, resolve, *, include_paths=False):
    entries = [Entry.model_validate(item) for item in declarations]
    if not entries:
        return []
    rows = []
    for entry, units in zip(
        entries, graph.load_units(root, entries, resolve), strict=True
    ):
        checker = _checker(root, entry, units)
        outcomes = checker.run(include_paths=include_paths)
        violations, unknown = verdict(checker, outcomes)
        unit = units.by_key[checker.model.entry]
        rows.append(
            {
                "name": entry.name,
                "path": unit.path,
                "line": unit.node.lineno,
                "status": "violation"
                if violations
                else "unverified"
                if unknown
                else "pass",
                "violations": [
                    {"rule": rule, "location": place, "trace": trace}
                    for (rule, place), trace in sorted(violations.items())
                ],
                "unverified": unknown,
            }
        )
        if include_paths:
            rows[-1]["paths"] = project(checker, outcomes)
            rows[-1]["bindings_resolved"] = not checker.model.unmatched
    return rows


def check(root, config_path, resolve):
    try:
        with (root / config_path).open("rb") as stream:
            entries = tomllib.load(stream).get("failure_paths", [])
        rows = scan(root.resolve(), entries, resolve)
    except (
        OSError,
        RuntimeError,
        ValueError,
        SyntaxError,
        SubprocessError,
    ) as error:
        print(f"Static failure paths failed: {error}", file=sys.stderr)
        return 2
    if not rows:
        print(
            "Static failure paths: no declared entry points", file=sys.stderr
        )
        return 1
    for row in rows:
        if row["status"] == "pass":
            continue
        print(
            f"{row['path']}:{row['line']}: {row['name']}: {row['status']}",
            file=sys.stderr,
        )
        for issue in row["violations"]:
            print(f"  {issue['rule']}: {issue['location']}", file=sys.stderr)
        for event in row["unverified"]:
            print(f"  {event}", file=sys.stderr)
    passed = sum(row["status"] == "pass" for row in rows)
    print(f"Static failure paths: {passed}/{len(rows)} passed")
    return int(passed != len(rows))
