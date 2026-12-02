"""Executable AN-T-4185 controls on the released Project data roles."""

import json
from dataclasses import replace
from hashlib import sha256
from shutil import copytree
from threading import RLock
from types import SimpleNamespace

import pytest
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_binding_publication import (
    publish_formal_binding,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_rebuild_store import (
    stage_formal_inputs,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.lifecycle_catalog import (
    publish_formal_catalog,
    publish_lifecycle_catalog,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_projection import (
    NativeQueryProjection,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime import (
    NativeQueryInputs,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.model_generation__pub import (
    open_serialized_model,
)

from test_an_t_4185_baseline import (
    accepted,
    capture_native,
    project,
)
from test_an_t_4185_rebuild import (
    MODEL,
    database,
    open_database,
    pending,
    transaction,
)

__all__ = ["accepted", "database", "project"]


def test_released_catalog_binding_and_applied_marker_commit_together(
    database,
    project,
    accepted,
    tmp_path,
):
    _, stage_dir, outcome, model = accepted
    project.instance_id = "first"
    project.manifest_ref = outcome["structure"]["project"]["ref"]
    descriptor = (stage_dir / "model.json").read_bytes()
    pin = stage_dir, model["model_sha256"], sha256(descriptor).hexdigest()

    def snapshot(name, purpose):
        path = tmp_path / name
        structure = {
            **outcome["structure"],
            "project": {**outcome["structure"]["project"], "purpose": purpose},
        }
        path.write_text(json.dumps(structure))
        return SimpleNamespace(**vars(project), structure_snapshot=path)

    initial = snapshot("initial.json", "prior")
    candidate = snapshot("candidate.json", "next")
    with open_database(database) as writer, open_database(database) as reader:
        publish_lifecycle_catalog(writer, pin, initial)
        with transaction(writer):
            stage_formal_inputs(
                writer, project.instance_id, "current", [(*MODEL, "input")]
            )
            writer.execute(
                "INSERT INTO ops.source_generations VALUES "
                "('atoms', ?, ?, 'current', ['.'], [])",
                [project.manifest_sha256, model["model_sha256"]],
            )
        (job,) = pending(writer)
        previous = reader.execute(
            "SELECT id FROM main.int_lifecycle_generation"
        ).fetchone()

        def fail(staged):
            assert (
                staged.execute(
                    "SELECT id FROM main.int_lifecycle_generation"
                ).fetchone()
                != previous
            )
            assert (
                reader.execute(
                    "SELECT id FROM main.int_lifecycle_generation"
                ).fetchone()
                == previous
            )
            raise RuntimeError("Dependent projection rejected")

        with (
            pytest.raises(RuntimeError, match="Dependent projection"),
            transaction(writer),
        ):
            publish_formal_catalog(writer, job, pin, candidate, fail)
        assert pending(reader) == [job]
        with transaction(writer):
            assert publish_formal_catalog(
                writer, job, pin, candidate, lambda _: True
            )
            assert (
                reader.execute(
                    "SELECT id FROM main.int_lifecycle_generation"
                ).fetchone()
                == previous
            )
            assert pending(reader) == [job]
        assert (
            reader.execute(
                "SELECT id FROM main.int_lifecycle_generation"
            ).fetchone()
            != previous
        )
        assert pending(reader) == []


def test_native_owner_keeps_prior_binding_on_rollback(
    database, project, accepted
):
    _, stage_dir, outcome, model = accepted
    with open_serialized_model(model) as compiled:
        selected = resolve_native_project(
            project.root,
            project.control_root.name,
            validate_manifest=compiled.validate_manifest,
        )
    capture = capture_native(selected)
    digest = sha256((stage_dir / "model.json").read_bytes()).hexdigest()
    scratch = selected.root / ".anechoic_tmp" / "manifest_runtime"

    def candidate(directory, purpose):
        generation = scratch / directory
        copytree(stage_dir, generation)
        path = generation / "structure.json"
        structure = outcome["structure"]
        path.write_text(
            json.dumps(
                {
                    **structure,
                    "project": {**structure["project"], "purpose": purpose},
                }
            )
        )
        return (
            replace(selected, structure_snapshot=path),
            NativeQueryInputs(
                None,
                frozenset(),
                {},
                model_generation=(
                    str(generation),
                    model["model_sha256"],
                    digest,
                ),
            ),
        )

    initial, prior_inputs = candidate("first", "prior")
    updated, candidate_inputs = candidate("second", "next")
    with open_database(database) as writer:
        publish_lifecycle_catalog(
            writer, prior_inputs.model_generation, initial
        )
        with transaction(writer):
            stage_formal_inputs(
                writer, selected.instance_id, "current", [(*MODEL, "input")]
            )
            writer.execute(
                "INSERT INTO ops.source_generations VALUES ('atoms', ?, ?, 'current', ['.'], [])",
                [selected.manifest_sha256, model["model_sha256"]],
            )
        (job,) = pending(writer, selected.instance_id)
        store = SimpleNamespace(
            _lock=RLock(),
            _connection=writer,
            _result_sessions=SimpleNamespace(
                publish=lambda operation: operation()
            ),
        )
        owner = SimpleNamespace(
            selection=initial,
            _projection_selection=initial,
            _inputs=prior_inputs,
            _interface_lock=RLock(),
            _owner=lambda: store,
            _transaction=lambda store: transaction(store._connection),
            _realization_epoch=0,
            _capture_epoch=0,
        )
        owner._admit_projection_selection = lambda value: (
            NativeQueryProjection._admit_projection_selection(owner, value)
        )
        owner._retain_capture = lambda value: (
            NativeQueryProjection._retain_capture(owner, value)
        )

        def stage(_):
            assert owner.selection is initial and owner._inputs is prior_inputs
            return False

        with pytest.raises(ValueError, match="output was not admitted"):
            publish_formal_binding(
                owner, job, updated, candidate_inputs, capture, stage
            )
        assert owner.selection is initial and owner._inputs is prior_inputs
        assert owner._capture_epoch == owner._realization_epoch == 0
        assert publish_formal_binding(
            owner, job, updated, candidate_inputs, capture, lambda _: True
        )
        assert owner.selection is updated and owner._inputs is candidate_inputs
        assert owner._capture is capture
        assert owner._capture_epoch == owner._realization_epoch == 1
        assert pending(writer, selected.instance_id) == []
