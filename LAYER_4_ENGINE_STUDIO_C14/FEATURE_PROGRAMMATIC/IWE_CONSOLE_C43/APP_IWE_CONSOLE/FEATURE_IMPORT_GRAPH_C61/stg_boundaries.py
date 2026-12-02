"""Prepare governing declarations and findings for one source snapshot."""

import json
from functools import cache

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
    build_code_access_ownership,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    check_realization_access,
)

from .call_graph import project_call_sites
from .realization_graph import _call_inputs, _call_rows
from .RESOLUTION.code_access_occurrences import code_access_occurrences
from .STATE_ANALYSIS.STATE_ANALYSIS__shared import (
    _read,
    analyze_state,
    prepare_state_inputs,
)


def _json(value):
    return None if value is None else json.dumps(value, default=dict)


def prepare_boundaries(
    root,
    control_root,
    snapshot,
    sources,
    nodes,
    python_roots,
    component_paths,
    python_image_imports=None,
    *,
    import_occurrences=None,
    defer_state=False,
):
    """Build rows from the same captured sources used for the import graph."""
    if snapshot is None:
        ownership, declarations, occurrences = None, [], ()
    else:
        package_nodes = {
            node[3]: node[0]
            for node in nodes
            if node[1] == "package" and node[3]
        }
        package_paths, occurrences = code_access_occurrences(
            root,
            sources,
            python_roots,
            python_image_imports=python_image_imports,
        )
        ownership = build_code_access_ownership(
            root,
            control_root,
            snapshot,
            package_paths | set(package_nodes) | set(component_paths),
            allow_unrealized=True,
        )
        declarations = _declarations(snapshot, ownership, package_nodes)
    access = (
        check_realization_access(None, sources)
        if ownership is None
        else check_realization_access(ownership, sources, occurrences)
    )
    if import_occurrences is None:
        return (
            declarations,
            access,
            analyze_state(root, sources, ownership=ownership),
        )

    @cache
    def read_source(path):
        return _read(root, path, sources[path])

    call_sites = collect_call_sites(
        sources, import_occurrences, ownership, read_source
    )
    state = (
        prepare_state_inputs(sources, ownership, read_source)
        if defer_state
        else analyze_state(
            root, sources, ownership=ownership, read_source=read_source
        )
    )
    return declarations, access, state, call_sites


def collect_call_sites(sources, occurrences, ownership, read_source):
    python, web = _call_inputs(sources, read_source)
    units, calls, web_sites = _call_rows(
        python, web, occurrences, include_sites=True
    )
    return project_call_sites(
        python, units, calls, ownership, web_sites=web_sites
    )


def _declarations(snapshot, ownership, package_nodes):
    declarations = []
    for kind, records in (
        ("Component", snapshot.components),
        ("Component Seed", snapshot.packages),
    ):
        for identity, record in records.items():
            boundaries = record.fields.get("boundaries") or {}
            if not any(key in boundaries for key in ("code", "state", "io")):
                continue
            owner = ownership.entries.get(identity)
            path = owner["path"] if owner else None
            node_key = (
                identity if kind == "Component" else package_nodes.get(path)
            )
            parent = record.parent if kind == "Component" else record.component
            declarations.append(
                (
                    kind,
                    identity,
                    node_key,
                    parent,
                    path,
                    record.ref,
                    record.fields.get("layer"),
                    *(
                        _json(boundaries.get(key))
                        for key in ("code", "state", "io")
                    ),
                )
            )
    return declarations
