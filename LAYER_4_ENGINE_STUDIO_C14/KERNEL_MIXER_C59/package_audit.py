"""Publish Package binding and Contract coverage from one native capture."""

from collections import defaultdict
from pathlib import Path, PurePosixPath
import sys
from types import SimpleNamespace

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import component_contract_fences  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import parse_component_manifest  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import native_header_view  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import read_component_contract  # fmt: skip

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import read_structure  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import read_component_seed_manifest  # fmt: skip
from .component_metrics import realization_component_paths
from .package_audit_rows import _audit_rows as _audit_rows
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import module_visibility  # fmt: skip


def replace_package_audit(
    connection, selection, capture, nodes, binding_states=None, *, tests
):
    """Replace the audit in the caller's transaction."""
    _ensure_audit_table(connection)
    if binding_states is None:
        binding_states = dict(
            connection.execute(
                "SELECT relative_path, binding_status FROM main.package_audit"
            ).fetchall()
        )
    packages = [
        (node[0], node[3])
        for node in nodes
        if node[1] == "package" and node[3]
    ]
    test_packages = {node[0] for node in nodes if node[6] == "Test Package"}
    test_sources, test_targets = _test_sets(tests)
    markers, pins = _audit_inputs(connection, nodes, binding_states)
    exact = {row["_exact_ref"]: row for row in capture.atoms}
    contracts, component_contracts = _contract_refs(
        selection, capture, {path for _, path in packages}
    )

    result = _audit_rows(
        packages,
        binding_states,
        pins,
        exact,
        selection,
        contracts,
        component_contracts,
        test_packages,
        test_sources,
        test_targets,
        markers,
    )
    connection.execute("DELETE FROM main.package_audit")
    if result:
        connection.executemany(
            "INSERT INTO main.package_audit VALUES (?, ?, ?, ?, ?, ?, ?, ?, "
            "?, ?, ?, ?)",
            result,
        )


def _ensure_audit_table(connection):
    connection.execute(
        "CREATE TABLE IF NOT EXISTS main.package_audit "
        "(package_key VARCHAR, relative_path VARCHAR, has_internal BOOLEAN, "
        "has_public BOOLEAN, has_spec_bind BOOLEAN, binding_status VARCHAR, "
        "all_pins_active BOOLEAN, pin_issues JSON, contract_ref VARCHAR, "
        "contract_covered BOOLEAN)"
    )
    connection.execute(
        "ALTER TABLE main.package_audit ADD COLUMN IF NOT EXISTS test_issue "
        "VARCHAR"
    )
    connection.execute(
        "ALTER TABLE main.package_audit ADD COLUMN IF NOT EXISTS "
        "component_contracts JSON"
    )


def _audit_inputs(connection, nodes, binding_states):
    markers = defaultdict(set)
    for node in nodes:
        if node[1] == "module" and node[3]:
            path = PurePosixPath(node[3])
            visibility = module_visibility(path.stem)
            if visibility:
                markers[path.parent.as_posix()].add(visibility)

    pins = defaultdict(list)
    for owner, kind, atom, version in connection.execute(
        "SELECT owner_path, entry_kind, atom_id, version FROM "
        "main.implementation_rmedo"
    ).fetchall():
        if binding_states.get(owner) == "valid":
            pins[owner].append((kind, f"{atom}@{version}"))

    return markers, pins


def _embedded_contract(row, path, carrier, embedded_contracts):
    if row["tier"] != 1:
        return
    try:
        fields, _ = parse_component_manifest(carrier.body, tier=1)
        if component_contract_fences(carrier.body) is not None:
            embedded_contracts[fields["component_id"]].append(
                row["_exact_ref"]
            )
    except ValueError as error:
        print(f"Invalid Component Manifest {path}: {error}", file=sys.stderr)


def _contract_context(row, edge):
    if (
        row["status_group"] != "Current"
        or edge.get("target_kind") != "Component"
    ):
        return None
    context = native_header_view(row["header_json"]).get("context", {})
    if context.get("template") not in (
        "component_contract",
        "component_seed_manifest",
        "component_manifest",
    ):
        return None
    if (
        context.get("template") != "component_contract"
        and context.get("lens") != "SPEC"
    ):
        return None
    return context


def _contract_candidates(selection, capture):
    edges = {edge["source_ref"]: edge for edge in capture.containment}
    specs = defaultdict(list)
    component_contracts = defaultdict(list)
    embedded_contracts = defaultdict(list)
    for row in capture.atoms:
        edge = edges.get(row["ref"], {})
        context = _contract_context(row, edge)
        if context is None:
            continue
        header = row["header_json"]
        path = Path(row["source_path"])
        carrier = (
            SimpleNamespace(  # pragma: anechoic-model-adapter - carrier parser
                metadata=header,
                body=row["_content_bytes"].decode("utf-8"),
            )
        )
        if context.get("template") == "component_manifest":
            _embedded_contract(row, path, carrier, embedded_contracts)
            continue
        _collect_contract(
            path, carrier, edge, context, selection, specs, component_contracts
        )

    component_contracts.update(embedded_contracts)
    return specs, component_contracts


def _collect_contract(
    path, carrier, edge, context, selection, specs, component_contracts
):
    if context.get("template") == "component_contract":
        try:
            fields = read_component_contract(
                path, carrier, edge["target_ref"], selection.project_prefix
            )
        except ValueError as error:
            print(
                f"Invalid Component Contract {path}: {error}",
                file=sys.stderr,
            )
            return
        if fields:
            component_contracts[edge["target_ref"]].append(fields["ref_id"])
        return
    try:
        fields = read_component_seed_manifest(
            path, carrier, edge["target_ref"], selection.project_prefix
        )
    except ValueError as error:
        print(
            f"Invalid Component Seed Manifest {path}: {error}",
            file=sys.stderr,
        )
        return
    if fields:
        specs[(edge["target_ref"], fields["component_seed_id"])].append(
            fields["ref_id"]
        )


def _contract_refs(selection, capture, package_paths):
    snapshot_path = getattr(selection, "structure_snapshot", None)
    if snapshot_path is None:
        return {}, {}
    try:
        snapshot = read_structure(snapshot_path)
        components = realization_component_paths(
            selection, snapshot, package_paths
        )
    except (OSError, ValueError) as error:
        print(
            f"Package Contract ownership unavailable: {error}", file=sys.stderr
        )
        return {}, {}

    specs, component_contracts = _contract_candidates(selection, capture)

    contracts = {}
    for path in package_paths:
        directory = PurePosixPath(path)
        parent = components.get(directory.parent.as_posix())
        matches = [
            ref
            for (component, package_id), refs in specs.items()
            if component == parent
            and directory.name.endswith("_" + package_id)
            for ref in refs
        ]
        if len(matches) == 1:
            contracts[path] = matches[0]
    component_refs = {}
    for path in package_paths:
        directory = PurePosixPath(path)
        for ancestor in (directory, *directory.parents):
            if ancestor != directory and ancestor.as_posix() in package_paths:
                break
            component = components.get(ancestor.as_posix())
            if component is not None:
                component_refs[path] = sorted(
                    component_contracts.get(component, [])
                )
                break
    return contracts, component_refs


def _test_sets(tests):
    return {source for source, _ in tests}, {target for _, target in tests}
