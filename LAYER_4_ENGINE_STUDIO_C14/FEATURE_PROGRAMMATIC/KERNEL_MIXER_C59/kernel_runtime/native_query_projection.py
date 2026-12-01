"""Native query source watching and projection refresh."""

from __future__ import annotations

from dataclasses import replace
from pathlib import PurePosixPath
import sys

from .. import boundary_tables, realization_projection
from .. import native_realization_helpers as realization_helpers
from ..native_projection import (
    project_native,
    project_native_delta,
    replace_component_metrics,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    carriers.header.header__shared import (
        project_goal_filename,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.capture.capture_process_client__pub import (
        NativeCapture,
        capture_project,
        projection_capture_request,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    require_capture_binding,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_merge__pub import (
    merge_delta,
    require_delta_scope,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.manifest_pin__pub import (
        NativeManifestChanged,
        check_native_manifest,
    )  # fmt: skip
from ..package_audit import replace_package_audit
from ..query_store import QueryStore
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    is_trace_path,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    ADAPTERS_C30__pub import (
        CEILINGS,
        ReadContext,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
        read_structure,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    NativeProjectSelection,
    resolve_native_project,
    realization_options,
)


class NativeQueryProjection:
    def _import_options(self, workbench: dict):
        return realization_options(self._root, workbench)

    def _prepare_realization(
        self,
        store,
        *,
        changes=None,
        force_parse=False,
        structure_changed=False,
    ):
        assert self._realization_options is not None
        assert self._realization_client is not None
        return realization_projection.prepare(
            store,
            self._realization_client,
            self.selection,
            self._realization_options,
            changes=changes,
            force_parse=force_parse,
            structure_changed=structure_changed,
        )

    def _publish_realization_metadata(
        self, store, capture, graph_metadata=None
    ):
        return realization_helpers.publish_metadata(
            self,
            store,
            capture,
            graph_metadata,
            boundary_tables,
            replace_package_audit,
            replace_component_metrics,
        )

    def _refresh_traces(self, store: QueryStore, paths: set[str]) -> None:
        realization_helpers.refresh_traces(
            self,
            store,
            paths,
            replace_package_audit,
        )

    def _watch_realization_changes(self, store: QueryStore, batch) -> None:
        try:
            paths = {
                path
                for change in batch
                for key in ("old_path", "new_path")
                if (path := change.get(key)) is not None
            }
            if self._only_trace_paths(paths):
                self._refresh_traces(store, paths)
                return
            snapshot = self.selection.structure_snapshot
            structure_changed = (
                snapshot is not None
                and snapshot.relative_to(self._root).as_posix() in paths
            )
            prepared = self._prepare_realization(
                store, changes=batch, structure_changed=structure_changed
            )
            if prepared is not None:

                def publish(graph, capture):
                    bindings = realization_projection.publish(
                        store, graph, prepared
                    )
                    self._publish_realization_metadata(
                        store, capture, bindings
                    )
                    if structure_changed:
                        from .lifecycle_catalog import (
                            publish_lifecycle_catalog,
                        )

                        publish_lifecycle_catalog(
                            store._connection,
                            self._inputs.model_generation,
                            self.selection,
                        )

                if structure_changed:
                    self._project(
                        store,
                        capture=self._capture,
                        before_commit=publish,
                        selection=self._projection_selection,
                    )
                else:
                    with store._lock, self._transaction(store):
                        publish(store._projection.graph, self._capture)
        except Exception as error:
            print(
                f"Realization Graph refresh failed. Batch discarded. {error}",
                file=sys.stderr,
            )

    def _watch_atom_changes(
        self, store: QueryStore, batch, pending, selection=None
    ):
        changed = self._atom_source_paths(batch)
        if changed is not None and not changed:
            return pending
        pending = (
            None if changed is None or pending is None else pending | changed
        )
        try:
            self._retain_capture(
                self._refresh_atom_sources(store, pending, selection)
            )
        except Exception as error:
            print(f"Native Atom refresh failed: {error}", file=sys.stderr)
            return pending
        return set()

    def _atom_source_paths(
        self, batch, directories=None
    ) -> set[PurePosixPath] | None:
        return realization_helpers.atom_source_paths(
            self, batch, project_goal_filename, directories
        )

    def atom_basis(self, scope):
        self._owner()
        selection = scope.selection or self._projection_selection
        self._admit_projection_selection(selection)
        same = selection == self._projection_selection
        paths = (
            self._atom_source_paths(scope.events, scope.directories)
            if same
            else None
        )
        request = None
        if paths is None or paths:
            request = projection_capture_request(
                selection,
                previous=self._capture if same else None,
                paths=paths,
                domains=self._inputs.status_domains,
            )
        return {"epoch": self._capture_epoch, "capture": request}

    def publish_atoms(self, submission, prepared_capture):
        with self._interface_lock:
            store = self._owner()
            if submission.epoch != self._capture_epoch:
                raise StaleProjectionBasis(
                    "Atom publication basis has changed"
                )
            selection = submission.selection or self._projection_selection
            self._admit_projection_selection(selection)
            domains = self._inputs.status_domains
            if submission.operation == "capture":
                require_capture_binding(prepared_capture, selection, domains)
                capture = prepared_capture
            else:
                if selection != self._projection_selection:
                    raise StaleProjectionBasis(
                        "Capture delta requires the same Project Manifest"
                    )
                manifest = selection.manifest_path.relative_to(
                    selection.root
                ).as_posix()
                require_delta_scope(
                    prepared_capture, submission.paths, manifest
                )
                capture = merge_delta(
                    self._capture,
                    prepared_capture,
                    selection.root,
                    selection.manifest_path,
                    domains,
                )
            self._retain_capture(
                self._publish_atom_capture(store, capture, selection)
            )
            return {"accepted": True, "epoch": self._capture_epoch}

    def _manifest_needs_reload(self, previous: NativeCapture | None) -> bool:
        reader = ReadContext(
            roots=[str(self.selection.root)], limits=dict(CEILINGS)
        )
        try:
            check_native_manifest(reader, self.selection, previous)
        except NativeManifestChanged, OSError:
            return True
        return False

    def _admit_projection_selection(self, selection):
        current = self.selection
        if (
            selection.root != current.root
            or selection.control_root != current.control_root
            or selection.control_relative != current.control_relative
            or selection.host_root != current.host_root
            or selection.instance_id != current.instance_id
            or selection.structure_snapshot != current.structure_snapshot
            or selection.project_name != current.project_name
            or selection.project_prefix != current.project_prefix
            or selection.manifest_ref.partition("@")[0]
            != current.manifest_ref.partition("@")[0]
        ):
            raise ValueError("Project identity changed. Restart required.")

    def _capture_for_projection(
        self, paths=None, selection=None
    ) -> tuple[NativeCapture, NativeProjectSelection]:
        if selection is not None and selection != self._projection_selection:
            return capture_project(
                selection,
                domains=self._inputs.status_domains,
                client=self._source_client,
            ), selection
        selection = self._projection_selection
        try:
            return capture_project(
                selection,
                previous=self._capture,
                paths=paths,
                domains=self._inputs.status_domains,
                client=self._source_client,
            ), selection
        except NativeManifestChanged:
            if self._inputs.validate_manifest is None:
                raise
            selection = resolve_native_project(
                self._root,
                self.selection.control_relative,
                validate_manifest=self._inputs.validate_manifest,
                require_atom_state=self._inputs.require_atom_state,
                require_atom_header=self._inputs.require_atom_header,
                require_manifest_summary=self._inputs.require_manifest_summary,
            )
            if (
                selection.project_name != self.selection.project_name
                or selection.project_prefix != self.selection.project_prefix
                or selection.manifest_ref.partition("@")[0]
                != self.selection.manifest_ref.partition("@")[0]
            ):
                raise ValueError(
                    "Project identity changed. Restart required."
                ) from None
            selection = replace(
                selection, structure_snapshot=self.selection.structure_snapshot
            )
            return capture_project(
                selection,
                domains=self._inputs.status_domains,
                client=self._source_client,
            ), selection

    def _refresh_atom_sources(
        self,
        store: QueryStore,
        paths: set[PurePosixPath] | None,
        selection=None,
    ) -> NativeCapture:
        capture, selection = self._capture_for_projection(paths, selection)
        return self._publish_atom_capture(store, capture, selection)

    def _retain_capture(self, capture):
        self._capture = capture
        self._capture_epoch += 1

    def _publish_atom_capture(self, store, capture, selection):
        previous = self._capture
        if capture != previous:
            before = {
                row["source_path"]: row["_source_sha256"]
                for row in previous.atoms
            }
            after = {
                row["source_path"]: row["_source_sha256"]
                for row in capture.atoms
            }
            paths = {
                PurePosixPath(path)
                for path in before.keys() | after.keys()
                if before.get(path) != after.get(path)
            }
            if not project_native_delta(
                store,
                capture,
                paths=paths,
                relation_types=self._inputs.relation_types,
                inverses=self._inputs.inverses,
                component_ids=self._component_ids(),
                selection=selection,
                before_commit=lambda graph: self._publish_realization_metadata(
                    store, capture
                ),
            ):
                self._project(store, capture=capture, selection=selection)
        self._projection_selection = selection
        return capture

    def _component_ids(self) -> list[str]:
        component_ids = ["C00"]
        if (
            self._realization_options is not None
            and self.selection.structure_snapshot is not None
        ):
            component_ids.extend(
                read_structure(self.selection.structure_snapshot).components
            )
        return component_ids

    def _project(
        self,
        store: QueryStore,
        *,
        use_retained=False,
        before_commit=None,
        capture: NativeCapture | None = None,
        read_only=False,
        selection=None,
    ) -> NativeCapture:
        if capture is None:
            if read_only:
                capture, selection = self._capture_for_projection(
                    selection=selection
                )
            else:
                capture = capture_project(
                    selection or self.selection,
                    domains=self._inputs.status_domains,
                    client=self._source_client,
                )
        selection = selection or self.selection

        def finish(graph) -> None:
            if before_commit is None:
                self._publish_realization_metadata(store, capture)
            else:
                before_commit(graph, capture)

        project_native(
            store,
            capture,
            relation_types=self._inputs.relation_types,
            component_ids=self._component_ids(),
            inverses=self._inputs.inverses,
            selection=selection,
            use_retained=use_retained,
            before_commit=finish,
        )
        self._projection_selection = selection
        return capture

    def _only_trace_paths(self, paths):
        return bool(paths) and all(
            is_trace_path(path)
            and not realization_projection.test_asset_change(self._root, path)
            and not PurePosixPath(path).is_relative_to(
                self.selection.control_relative
            )
            for path in paths
        )
