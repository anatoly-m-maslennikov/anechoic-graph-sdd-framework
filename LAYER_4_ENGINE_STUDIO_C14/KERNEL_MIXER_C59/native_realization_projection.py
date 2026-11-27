"""Realization configuration and projection refresh."""

from __future__ import annotations

from pathlib import Path, PurePosixPath
import keyword
import sys

from . import boundary_tables, realization_projection
from .component_projection import replace_component_metrics
from .import_cache import read_import_sources
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import NativeCapture  # fmt: skip
from .package_audit import replace_package_audit
from .query_store import QueryStore
from IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61 \
    .import_graph__shared import (
        PACKAGE_SUFFIX,
        SUFFIX,
        native_trace_snapshot,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import read_structure  # fmt: skip


class NativeRealizationProjection:
    def _import_options(self, workbench: dict):
        config = workbench.get("import_graph", {})
        if config is False:
            return None
        if not isinstance(config, dict):
            raise ValueError(
                "runtime.iwe_console.import_graph must be a mapping or false"
            )
        result = []
        for name, default in (("python_roots", None), ("include", [])):
            values = config.get(name, default)
            if name == "python_roots" and name not in config:
                result.append(None)
                continue
            if not isinstance(values, list) or any(
                not isinstance(value, str) or not value for value in values
            ):
                raise ValueError(
                    f"import_graph.{name} must be a list of Project-relative "
                    "paths"
                )
            for value in values:
                path = Path(value)
                if (
                    path.is_absolute()
                    or ".." in path.parts
                    or not (self._root / path)
                    .resolve()
                    .is_relative_to(self._root.resolve())
                ):
                    raise ValueError(
                        f"import_graph.{name} paths must be inside the Project"
                    )
                if name == "include" and (
                    path == Path(".") or (self._root / path).is_dir()
                ):
                    raise ValueError(
                        "import_graph.include paths must name source files"
                    )
            result.append(tuple(values))
        validated = self._image_import_options(config)
        return result[0], result[1], validated

    def _image_import_options(self, config):
        image_imports = config.get("python_image_imports", {})
        if not isinstance(image_imports, dict):
            raise ValueError(
                "import_graph.python_image_imports must be a mapping"
            )
        validated = {}
        for value, modules in image_imports.items():
            if not isinstance(value, str) or not value:
                raise ValueError(
                    "import_graph.python_image_imports keys must name Python source files"
                )
            path = Path(value)
            if (
                path.is_absolute()
                or ".." in path.parts
                or not (self._root / path)
                .resolve()
                .is_relative_to(self._root.resolve())
            ):
                raise ValueError(
                    "import_graph.python_image_imports paths must be inside the Project"
                )
            if (
                path.as_posix() != value
                or path.suffix != ".py"
                or (self._root / path).is_dir()
            ):
                raise ValueError(
                    "import_graph.python_image_imports keys must name Python source files"
                )
            if not isinstance(modules, list) or any(
                not isinstance(module, str)
                or not module
                or any(
                    not part.isidentifier() or keyword.iskeyword(part)
                    for part in module.split(".")
                )
                for module in modules
            ):
                raise ValueError(
                    "import_graph.python_image_imports values must be lists of dotted Python module names"
                )
            validated[value] = tuple(modules)
        return validated

    def _prepare_realization(
        self,
        store,
        *,
        changes=None,
        force_parse=False,
        structure_changed=False,
    ):
        assert self._realization_options is not None
        return realization_projection.prepare(
            store,
            self._root,
            self.selection,
            self._realization_options,
            read_structure,
            changes=changes,
            force_parse=force_parse,
            structure_changed=structure_changed,
        )

    def _publish_realization_metadata(
        self,
        store: QueryStore,
        capture: NativeCapture,
        binding_states: dict[str, str] | None = None,
        *,
        atoms_only=False,
    ) -> None:
        from .component_metrics import measure_components, refresh_spec_sizes

        connection = store._connection
        if self._realization_options is None:
            connection.execute("DROP TABLE IF EXISTS main.component_metrics")
            connection.execute("DROP TABLE IF EXISTS main.package_audit")
            boundary_tables.remove_boundaries(connection)
            return
        nodes = connection.execute(
            "SELECT node_key, kind, language, relative_path, scan_status, package_key, package_type FROM main.import_nodes"
        ).fetchall()
        tests = connection.execute(
            "SELECT source_key, target_key FROM main.test_edges"
        ).fetchall()
        replace_package_audit(
            connection,
            self.selection,
            capture,
            nodes,
            binding_states,
            tests=tests,
        )
        if atoms_only:
            measurements = refresh_spec_sizes(
                connection, capture, self.selection.project_prefix
            )
        else:
            sources = read_import_sources(connection)
            try:
                measurements = measure_components(
                    self.selection, capture, sources, nodes, tests
                )
            except (OSError, RuntimeError, ValueError) as error:
                print(
                    f"Component metrics unavailable: {error}", file=sys.stderr
                )
                measurements = []
        replace_component_metrics(connection, measurements)

    def _refresh_traces(self, store: QueryStore, paths: set[str]) -> None:
        owners = self._trace_owners(paths)
        connection = store._connection
        with store._lock, self._transaction(store):
            nodes = []
            for kind, relative in owners:
                nodes.extend(
                    connection.execute(
                        "SELECT node_key, kind, language, relative_path, "
                        "scan_status, package_key "
                        "FROM main.import_nodes WHERE kind = ? AND relative_path = ?",
                        [kind, relative],
                    ).fetchall()
                )
            traces, states = native_trace_snapshot(self._root, nodes)
            for _, kind, _, relative, _, _ in nodes:
                connection.execute(
                    "DELETE FROM main.implementation_rmedo "
                    "WHERE owner_path = ?",
                    [relative],
                )
                if kind == "package":
                    states.setdefault(relative, "missing")
            if traces:
                connection.executemany(
                    "INSERT INTO main.implementation_rmedo "
                    "VALUES (?, ?, ?, ?, ?)",
                    traces,
                )
            if states:
                self._refresh_trace_audit(connection, states)

    def _trace_owners(self, paths):
        owners = set()
        for relative in paths:
            path = PurePosixPath(relative)
            parent_name = path.parent.name or self._root.name
            if (
                path.name == parent_name + PACKAGE_SUFFIX
                or path.name == parent_name + ".p" + SUFFIX
            ):
                owners.add(("package", path.parent.as_posix()))
            elif path.name.endswith(SUFFIX) and path.name != SUFFIX:
                owners.add(
                    (
                        "module",
                        path.with_name(
                            path.name.removesuffix(SUFFIX)
                        ).as_posix(),
                    )
                )
        return owners

    def _refresh_trace_audit(self, connection, states):
        retained = dict(
            connection.execute(
                "SELECT relative_path, binding_status FROM main.package_audit"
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
