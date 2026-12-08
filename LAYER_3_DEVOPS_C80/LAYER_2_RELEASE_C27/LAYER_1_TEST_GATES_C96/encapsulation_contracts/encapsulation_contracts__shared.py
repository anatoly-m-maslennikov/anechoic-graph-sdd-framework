"""Run encapsulation checks driven by declared boundaries."""

from pathlib import Path
from subprocess import SubprocessError
import sys
import tomllib

from ..module_encapsulation import module_encapsulation__shared as imports
from ..source_inventory import source_inventory__shared as sources
from . import binding_coverage
from .contract_model import EncapsulationContract
from .contract_symbols import Symbols
from .declared_interfaces import interface_types
from .extension_points import extension_points
from .protected_callbacks import protected_callbacks
from .reference_checks import owned_values
from .readonly_inputs import read_only_inputs


_CHECKS = (
    interface_types,
    owned_values,
    extension_points,
    protected_callbacks,
    read_only_inputs,
)


def _contracts(declarations):
    return [
        EncapsulationContract.model_validate(entry) for entry in declarations
    ]


def _scan(root, contracts, inventory, resolve):
    if not contracts:
        return []
    paths = {Path(path) for item in contracts for path in item.sources}
    missing = paths - inventory
    if missing:
        raise ValueError(
            f"encapsulation sources outside the Python inventory: {sorted(missing)}"
        )
    trees = {
        path.as_posix(): sources.parse_python(root, path)
        for path in sorted(paths)
    }
    graph = imports.ImportGraph(
        resolve({"operation": "python_module_bindings", "paths": list(trees)})
    )
    units, calls = resolve(
        {"operation": "python_unit_sites", "paths": list(trees)}
    )
    results = []
    for contract in contracts:
        symbols = Symbols(
            {path: trees[path] for path in contract.sources},
            units,
            graph,
            calls,
        )
        findings = sorted(
            {row for check in _CHECKS for row in check(symbols, contract)}
        )
        results.append((contract, findings))
    return results


def scan(root, declarations, resolve):
    contracts = _contracts(declarations)
    if not contracts:
        return []
    results = _scan(root, contracts, set(sources.python_paths(root)), resolve)
    return sorted({row for _, findings in results for row in findings})


def report(root, declarations, resolve):
    paths = set(sources.python_paths(root))
    results = _scan(root, _contracts(declarations), paths, resolve)
    bindings = binding_coverage.binding_inventory(paths, resolve)
    rows = binding_coverage.coverage_rows(bindings, results)
    return {
        "summary": binding_coverage.coverage_summary(bindings, rows),
        "boundaries": rows,
        "spec_bindings": binding_coverage.binding_rows(bindings, rows),
    }


def check(root, config_path, resolve):
    try:
        with (root / config_path).open("rb") as stream:
            entries = tomllib.load(stream).get("encapsulation_contracts", [])
        coverage = report(root.resolve(), entries, resolve)
    except (
        OSError,
        RuntimeError,
        ValueError,
        SyntaxError,
        SubprocessError,
    ) as error:
        print(
            f"Static encapsulation contracts failed: {error}", file=sys.stderr
        )
        return 2
    for boundary in coverage["boundaries"]:
        pins = sorted(
            {
                f"{atom}@{version}"
                for entries in boundary["sources"].values()
                for binding in entries
                for _, atom, version in binding["pins"]
            }
        )
        bound = sum(
            any(binding["status"] == "valid" for binding in entries)
            for entries in boundary["sources"].values()
        )
        print(
            f"{boundary['name']}: {boundary['status']} "
            f"(code: {boundary['code_status']}, "
            f"Spec-bound sources: {bound}/{len(boundary['sources'])}, "
            f"pins: {', '.join(pins) or 'none'})"
        )
        for path, line, rule, status, detail in boundary["findings"]:
            print(
                f"{path}:{line}: [{rule}] {status}: {detail}", file=sys.stderr
            )
    summary = coverage["summary"]
    print(
        f"Static encapsulation contracts: {summary['verified']} verified, "
        f"{summary['violations']} with violations, {summary['unverified']} unverified. "
        f"Checks declared for {summary['owners_with_declared_checks']}/"
        f"{summary['bound_python_owners']} Spec-bound Python owners."
    )
    return int(bool(summary["violations"] or summary["unverified"]))
