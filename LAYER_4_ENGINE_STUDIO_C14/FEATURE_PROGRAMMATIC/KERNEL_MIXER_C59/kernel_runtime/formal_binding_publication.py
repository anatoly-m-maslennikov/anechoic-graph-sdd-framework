"""Switch the Project owner's active binding after its transaction commits."""

from dataclasses import replace
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    require_capture_binding,
)

from .lifecycle_catalog import publish_formal_catalog


def _runtime_parameters(parameters):
    settings = dict(parameters)
    project = dict(settings.get("project", {}))
    project.pop("component_destinations", None)
    settings["project"] = project
    return settings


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
        current = owner.selection
        owner._admit_projection_selection(
            replace(selection, structure_snapshot=current.structure_snapshot)
        )
        if (
            _runtime_parameters(selection.parameters)
            != _runtime_parameters(current.parameters)
            or inputs.realization_options != owner._inputs.realization_options
        ):
            raise ValueError(
                "Runtime configuration changed during formal rebuild"
            )
        pin = inputs.model_generation
        if pin is None:
            raise ValueError(
                "Formal binding requires an attested Model generation"
            )
        directory = Path(pin[0])
        snapshot = selection.structure_snapshot
        if (
            directory.parent
            != current.root / ".anechoic_tmp" / "manifest_runtime"
            or directory.resolve(strict=True) != directory
            or snapshot != directory / "structure.json"
            or snapshot.resolve(strict=True) != snapshot
        ):
            raise ValueError(
                "Formal candidate is outside its Project compiler directory"
            )
        require_capture_binding(capture, selection, inputs.status_domains)
        store = owner._owner()

        def attempt():
            with owner._transaction(store):
                return publish_formal_catalog(
                    store._connection,
                    job,
                    pin,
                    selection,
                    stage_projections,
                    realization_generation=realization_generation,
                )

        with store._lock:
            admitted = store._result_sessions.publish(attempt)
            if admitted:
                owner.selection = selection
                owner._projection_selection = selection
                owner._inputs = inputs
                owner._retain_capture(capture)
                owner._archive_pending = capture.deferred_archives or ()
                owner._realization_epoch += 1
        return admitted
