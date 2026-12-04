"""Switch the Project owner's active binding after its transaction commits."""

from dataclasses import replace
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    require_capture_binding,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    read_structure,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
)

from ..native_projection import project_native
from .atom_staging import stage_atoms
from .formal_rebuild_store import _pending
from .lifecycle_catalog import publish_formal_catalog, save_restart_selection


class FormalBasisRefused(StaleProjectionBasis):
    """Carry a bounded owner-side refusal reason to the HTTP boundary."""

    def __init__(self, reason):
        super().__init__("Formal publication basis has changed")
        self.reason = reason


def _runtime_parameters(parameters):
    settings = dict(parameters)
    project = dict(settings.get("project", {}))
    project.pop("component_destinations", None)
    settings["project"] = project
    return settings


def _admit_candidate(owner, selection, inputs, capture):
    current = owner.selection
    owner._admit_projection_selection(
        replace(selection, structure_snapshot=current.structure_snapshot)
    )
    if (
        _runtime_parameters(selection.parameters)
        != _runtime_parameters(current.parameters)
        or inputs.realization_options != owner._inputs.realization_options
    ):
        raise ValueError("Runtime configuration changed during formal rebuild")
    pin = inputs.model_generation
    if pin is None:
        raise ValueError(
            "Formal binding requires an attested Model generation"
        )
    directory = Path(pin[0])
    snapshot = selection.structure_snapshot
    if (
        directory.parent != current.root / ".anechoic_tmp" / "manifest_runtime"
        or directory.resolve(strict=True) != directory
        or snapshot != directory / "structure.json"
        or snapshot.resolve(strict=True) != snapshot
    ):
        raise ValueError(
            "Formal candidate is outside its Project compiler directory"
        )
    require_capture_binding(capture, selection, inputs.status_domains)
    return pin


def publish_formal_binding(
    owner,
    job,
    selection,
    inputs,
    capture,
    stage_projections,
    *,
    realization_generation=None,
):
    """Publish a prepared candidate under the released Project writer locks."""
    with owner._interface_lock:
        pin = _admit_candidate(owner, selection, inputs, capture)
        snapshot = selection.structure_snapshot
        store = owner._owner()

        staged_results = {}
        component_ids = ["C00"]
        if owner._realization_options is not None:
            component_ids.extend(read_structure(snapshot).components)

        def before_commit(graph):
            def publish_dependents(connection):
                staged_hashes = dict(
                    connection.execute(
                        "SELECT relative_path, sha256 FROM src.atom_carriers WHERE sha256 IS NOT NULL"
                    ).fetchall()
                )
                if (
                    capture.deferred_archives is not None
                    or staged_hashes != capture.carrier_hashes
                ):
                    raise StaleProjectionBasis(
                        "Compiler capture differs from committed Atom sources"
                    )
                if stage_projections(connection, graph) is not True:
                    return False
                stage_atoms(
                    connection, capture, selection, model_sha256=pin[1]
                )
                save_restart_selection(connection, selection)
                staged_results.update(store.prepare_result_rebuild())
                return True

            if not publish_formal_catalog(
                store._connection,
                job,
                pin,
                selection,
                publish_dependents,
                realization_generation=realization_generation,
                include_structure=True,
            ):
                raise StaleProjectionBasis(
                    "Formal publication basis has changed"
                )

        def attempt():
            staged_results.clear()
            project_native(
                store,
                capture,
                relation_types=inputs.relation_types,
                inverses=inputs.inverses,
                component_ids=component_ids,
                selection=selection,
                before_commit=before_commit,
            )

        with store._lock:
            if not _pending(store._connection, job):
                raise FormalBasisRefused("pending_basis")
            try:
                store._result_sessions.publish(attempt)
            except StaleProjectionBasis as error:
                raise FormalBasisRefused("stale_basis") from error
            owner.selection = selection
            owner._projection_selection = selection
            owner._inputs = inputs
            owner._retain_capture(capture)
            owner._archive_pending = capture.deferred_archives or ()
            owner._realization_epoch += 1
            owner._workspaces.replace_result_ids(
                store.commit_result_rebuild(staged_results, preserve_ids=True)
            )
            (generation,) = store._connection.execute(
                "SELECT id FROM ontology.applicable_model WHERE instance_id = ?",
                [job.project],
            ).fetchone()
        return {"instance_id": job.project, "catalog_generation": generation}
