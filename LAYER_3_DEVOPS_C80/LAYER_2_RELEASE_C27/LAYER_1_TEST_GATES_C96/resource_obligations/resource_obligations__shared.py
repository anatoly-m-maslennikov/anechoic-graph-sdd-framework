"""Check declared resource lifetimes against Python Code Units."""

from pathlib import Path
from subprocess import SubprocessError
import sys
import tomllib

from ..source_inventory import source_inventory__shared as sources
from .obligation_check import Check
from .obligation_flow import Flow as Flow
from .obligation_model import CallSite as CallSite, Dispatch as Dispatch
from .obligation_model import Obligation
from .obligation_sites import Model as Model
from .obligation_sites import Units
from .obligation_state import merge as merge


def _verdict(check):
    outcomes = check.run()
    violations = [
        item for item in outcomes if item.pending and not item.uncertain
    ]
    if violations:
        witness = min(violations, key=lambda item: len(item.trace))
        failures = dict.fromkeys(
            item.failure for item in violations if item.failure
        )
        return "violation", (
            *witness.trace,
            f"{witness.exit} exit with resource still live",
            *(
                f"Also leaks after {failure}"
                for failure in failures
                if failure != witness.failure
            ),
        )
    if check.model.unmatched:
        return "unverified", tuple(
            f"unmatched model {item}" for item in check.model.unmatched
        )
    if unknown := next((item for item in outcomes if item.uncertain), None):
        return "unverified", unknown.trace
    return "pass", ()


def load_units(root, declarations, resolve):
    allowed = set(sources.python_paths(root))
    paths = {Path(path) for item in declarations for path in item.sources}
    if paths - allowed:
        raise ValueError(
            f"sources outside the Python inventory: {sorted(paths - allowed)}"
        )
    trees = {
        path.as_posix(): sources.parse_python(root, path)
        for path in sorted(paths)
    }
    rows, calls = resolve(
        {"operation": "python_unit_sites", "paths": list(trees)}
    )
    return [
        Units({path: trees[path] for path in item.sources}, rows, calls)
        for item in declarations
    ]


def scan(root, declarations, resolve):
    obligations = [Obligation.model_validate(item) for item in declarations]
    if not obligations:
        return []
    results = []
    for obligation, units in zip(
        obligations, load_units(root, obligations, resolve), strict=True
    ):
        check = Check(obligation, units)
        status, trace = _verdict(check)
        unit = check.units.by_key[check.model.entry]
        results.append(
            (unit.path, unit.node.lineno, obligation.name, status, trace)
        )
    return results


def check(root, config_path, resolve):
    try:
        with (root / config_path).open("rb") as handle:
            entries = tomllib.load(handle).get("resource_obligations", [])
        rows = scan(root.resolve(), entries, resolve)
    except (
        OSError,
        RuntimeError,
        ValueError,
        SyntaxError,
        SubprocessError,
    ) as error:
        print(f"Static resource obligations failed: {error}", file=sys.stderr)
        return 2
    for path, line, name, status, trace in rows:
        if status != "pass":
            print(f"{path}:{line}: {name}: {status}", file=sys.stderr)
            for event in trace:
                print(f"  {event}", file=sys.stderr)
    passed = sum(status == "pass" for _, _, _, status, _ in rows)
    print(f"Static resource obligations: {passed}/{len(rows)} passed")
    return int(passed != len(rows))
