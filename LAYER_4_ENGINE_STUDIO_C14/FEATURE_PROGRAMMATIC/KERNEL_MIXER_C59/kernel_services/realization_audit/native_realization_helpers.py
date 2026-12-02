"""Prepare realization options and refresh its published metadata."""

import json
from pathlib import PurePosixPath

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    PACKAGE_SUFFIX,
    SUFFIX,
    request_realization,
)


def publish_metadata(
    self,
    store,
    capture,
    graph_metadata,
    boundary_tables,
    replace_package_audit,
    replace_component_metrics,
    *,
    selection=None,
):
    from ..component_metrics import (
        _spec_sizes,
        combine_component_sizes,
        refresh_spec_sizes,
    )
    from .realization_issues import create_realization_issues

    selection = selection or self.selection
    connection = store._connection
    if self._realization_options is None:
        connection.execute("DROP VIEW IF EXISTS mrt.issues_packages")
        connection.execute("DROP VIEW IF EXISTS mrt.issues_realization")
        connection.execute("DROP VIEW IF EXISTS main.component_metrics")
        connection.execute("DROP VIEW IF EXISTS main.package_audit")
        connection.execute("DROP VIEW IF EXISTS mrt.packages")
        connection.execute("DROP TABLE IF EXISTS biz.component_metrics")
        connection.execute("DROP TABLE IF EXISTS int.package_audit")
        boundary_tables.remove_boundaries(connection)
        return
    nodes = connection.execute(
        "SELECT node_key, kind, language, relative_path, scan_status, "
        "package_key, package_type FROM main.import_nodes"
    ).fetchall()
    tests = connection.execute(
        "SELECT source_key, target_key FROM main.test_edges"
    ).fetchall()
    binding_states, sizes = (
        graph_metadata if graph_metadata is not None else (None, None)
    )
    replace_package_audit(
        connection, selection, capture, nodes, binding_states, tests=tests
    )
    create_realization_issues(connection)
    table = connection.execute(
        "SELECT 1 FROM information_schema.tables WHERE table_schema = 'ops' "
        "AND table_name = 'realization_analysis_inputs'"
    ).fetchone()
    pending = (
        connection.execute(
            "SELECT payload FROM ops.realization_analysis_inputs"
        ).fetchone()
        if table
        else None
    )
    if pending is not None:
        inputs = json.loads(pending[0])
        if inputs["sizes"] is not None:
            totals = {component: [0] * 9 for component in inputs["sizes"]}
            _spec_sizes(capture, selection.project_prefix, totals)
            inputs["specs"] = {
                component: values[:3] for component, values in totals.items()
            }
            connection.execute("DELETE FROM ops.realization_analysis_inputs")
            connection.execute(
                "INSERT INTO ops.realization_analysis_inputs VALUES (?)",
                [json.dumps(inputs, allow_nan=False)],
            )
            connection.execute("DROP VIEW IF EXISTS main.component_metrics")
            connection.execute("DROP TABLE IF EXISTS biz.component_metrics")
            return
    if sizes is None:
        measurements = refresh_spec_sizes(
            connection, capture, selection.project_prefix
        )
    else:
        measurements = combine_component_sizes(
            capture, selection.project_prefix, sizes
        )
    replace_component_metrics(connection, measurements)


def trace_nodes(connection, root, paths):
    nodes = []
    for kind, relative in sorted(_trace_owners(root, paths)):
        nodes.extend(
            connection.execute(
                "SELECT node_key, kind, language, relative_path, "
                "scan_status, package_key FROM main.import_nodes "
                "WHERE kind = ? AND relative_path = ?",
                [kind, relative],
            ).fetchall()
        )
    return nodes


def publish_traces(self, connection, nodes, result, replace_package_audit):
    traces, states = result
    for _, kind, _, relative, _, _ in nodes:
        connection.execute(
            "DELETE FROM int.spec_bind_entries WHERE owner_path = ?",
            [relative],
        )
        if kind == "package":
            states.setdefault(relative, "missing")
    if traces:
        connection.executemany(
            "INSERT INTO int.spec_bind_entries VALUES (?, ?, ?, ?, ?)",
            traces,
        )
    if states:
        _refresh_trace_audit(self, connection, states, replace_package_audit)


def refresh_traces(self, store, paths, replace_package_audit, after_stage):
    from .realization_projection import publish_trace_evidence

    connection = store._connection
    with store._lock, self._transaction(store):
        nodes = trace_nodes(connection, self._root, paths)
        result = request_realization(
            self._realization_client,
            "traces",
            nodes=nodes,
            include_capture=True,
        )
        publish_trace_evidence(
            connection, result, self.selection, self._inputs.model_generation
        )
        publish_traces(
            self, connection, nodes, result["trace"], replace_package_audit
        )
        after_stage()


def atom_source_paths(self, batch, project_goal_filename, directories=None):
    control = self.selection.control_relative
    generated = control / "000_ANECHOIC_framework"
    files: set[PurePosixPath] = set()
    for change in batch:
        for key in ("old_path", "new_path"):
            raw_path = change.get(key)
            if raw_path is None:
                continue
            path = PurePosixPath(raw_path)
            if (
                not path.is_relative_to(control)
                and not (
                    len(path.parts) == 1
                    and (
                        path
                        == self.selection.manifest_path.relative_to(self._root)
                        or project_goal_filename(path.name)
                    )
                )
            ) or path.is_relative_to(generated):
                continue
            if (
                path.suffix == ".md"
                or (
                    (self._root / path).is_dir()
                    if directories is None
                    else raw_path in directories
                )
                or (
                    key == "old_path"
                    and any(
                        raw_path != row["source_path"]
                        and row["source_path"].startswith(raw_path + "/")
                        for row in self._capture.atoms
                    )
                )
            ):
                files.add(path)
    return files


def _trace_owners(root, paths):
    owners = set()
    for relative in paths:
        path = PurePosixPath(relative)
        parent_name = path.parent.name or root.name
        if (
            path.name == parent_name + PACKAGE_SUFFIX
            or path.name == parent_name + ".p" + SUFFIX
        ):
            owners.add(("package", path.parent.as_posix()))
        elif path.name.endswith(SUFFIX) and path.name != SUFFIX:
            owners.add(
                (
                    "module",
                    path.with_name(path.name.removesuffix(SUFFIX)).as_posix(),
                )
            )
    return owners


def _refresh_trace_audit(self, connection, states, replace_package_audit):
    retained = dict(
        connection.execute(
            "SELECT relative_path, binding_status FROM int.package_audit"
        ).fetchall()
    )
    retained.update(states)
    nodes = connection.execute(
        "SELECT node_key, kind, language, relative_path, scan_status, "
        "package_key, package_type "
        "FROM main.import_nodes"
    ).fetchall()
    tests = connection.execute(
        "SELECT source_key, target_key FROM main.test_edges"
    ).fetchall()
    replace_package_audit(
        connection,
        self.selection,
        self._capture,
        nodes,
        retained,
        tests=tests,
    )
