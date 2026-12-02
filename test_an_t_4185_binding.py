"""Executable AN-T-4185 controls on the released Project data roles."""

import json
from dataclasses import replace
from hashlib import sha256
from importlib import import_module
from io import BytesIO
from os import environ
from pathlib import Path
from shutil import copytree
from threading import RLock
from types import SimpleNamespace
from uuid import uuid4

import httpx2
import pytest
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    lifecycle_capture_records,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    FormalJobBasis,
    FormalPublication,
    KernelBinding,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.atom_publication import (
    _receive_formal,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_binding_publication import (
    publish_formal_binding,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_rebuild_store import (
    create_formal_rebuild_store,
    stage_formal_inputs,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.lifecycle_catalog import (
    publish_formal_catalog,
    publish_lifecycle_catalog,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime import (
    NativeQueryInputs,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_service_owner import (
    NativeQueryOwner,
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
    project, accepted, monkeypatch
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
                frozenset({"IS_CONTAINED_BY", "CONTAINS"}),
                {"IS_CONTAINED_BY": "CONTAINS"},
                extension_directory=Path(
                    environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"]
                ),
                model_generation=(
                    str(generation),
                    model["model_sha256"],
                    digest,
                ),
            ),
        )

    initial, prior_inputs = candidate("first", "prior")
    updated, candidate_inputs = candidate("second", "next")
    owner = NativeQueryOwner(initial, prior_inputs)
    try:
        owner.start(local_watcher=False, capture=capture)
        writer = owner._store._connection
        with transaction(writer):
            create_formal_rebuild_store(writer)
            (generation,) = writer.execute(
                "SELECT generation::VARCHAR FROM ops.source_generations WHERE scope = 'atoms'"
            ).fetchone()
            stage_formal_inputs(
                writer, selected.instance_id, generation, [(*MODEL, "input")]
            )
        (job,) = pending(writer, selected.instance_id)
        (prior_catalog,) = writer.execute(
            "SELECT id FROM ontology.applicable_model"
        ).fetchone()
        prior_epoch = owner._capture_epoch
        prior_graph_epoch = owner._realization_epoch

        def stage(*_):
            assert owner.selection is initial and owner._inputs is prior_inputs
            return False

        with pytest.raises(ValueError, match="output was not admitted"):
            publish_formal_binding(
                owner, job, updated, candidate_inputs, capture, stage
            )
        assert owner.selection is initial and owner._inputs is prior_inputs
        assert owner._capture_epoch == prior_epoch
        assert owner._realization_epoch == prior_graph_epoch
        assert writer.execute(
            "SELECT id FROM ontology.applicable_model"
        ).fetchone() == (prior_catalog,)
        assert pending(writer, selected.instance_id) == [job]
        extra = replace(
            capture,
            carrier_hashes={
                **capture.carrier_hashes,
                "_anechoic_anechoic/uncommitted.md": "0" * 64,
            },
        )
        assert not publish_formal_binding(
            owner, job, updated, candidate_inputs, extra, lambda *_: True
        )
        assert pending(writer, selected.instance_id) == [job]
        submission = FormalPublication(
            instance_id=selected.instance_id,
            model_pin=prior_inputs.model_generation,
            job=FormalJobBasis(
                project=job.project,
                rebuilder=job.rebuilder,
                scope=job.scope,
                digest=job.digest,
                basis=job.basis,
            ),
            binding=KernelBinding(
                selection=updated,
                model_pin=candidate_inputs.model_generation,
                relation_types=candidate_inputs.relation_types,
                inverses=candidate_inputs.inverses,
                requires_atom_state=False,
                requires_atom_header=False,
                requires_manifest_summary=False,
                ticket_labels=(),
                status_domains={},
                realization_options=None,
            ),
        )
        backend = import_module(
            "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
            "FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client"
        )
        reader = SimpleNamespace(
            instance_id=selected.instance_id,
            select=lambda sql: writer.execute(sql).fetchall(),
        )
        monkeypatch.setattr(backend, "KernelRead", lambda *a, **kw: reader)
        monkeypatch.setattr(
            backend,
            "SourceProviders",
            lambda *a: SimpleNamespace(close=lambda: None),
        )
        rebounds = []
        calls = []

        def lost_reply(path, submitted, **_):
            stream = BytesIO(
                b"".join(
                    json.dumps(row).encode() + b"\n"
                    for row in lifecycle_capture_records(capture)
                )
                + b"null\n"
            )
            receipt = _receive_formal(
                owner,
                uuid4(),
                submitted.model_dump_json(),
                stream,
                make_inputs=lambda _: candidate_inputs,
            )
            calls.append((path, receipt))
            raise httpx2.ReadError("Reply lost after commit")

        client = backend.KernelClient.__new__(backend.KernelClient)
        client.selection = selected
        client.database_socket = "fixture"
        client._interface_lock = RLock()
        client._model_pin = prior_inputs.model_generation
        client._publish_capture = lost_reply
        client._source = SimpleNamespace(rebind_structure=rebounds.append)
        assert client._recover_formal_publication(job) is None
        rows = client.read_committed_specs(job)
        assert [row["exact_ref"] for row in rows] == [selected.manifest_ref]
        runtime = import_module(
            "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
            "FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.runtime"
        )
        compiler = runtime.Orchestrator()
        compiled = runtime.compile_committed_generation(
            selected,
            updated.structure_snapshot.parent,
            job.basis,
            {
                "spec_rows": rows,
                "manifest_path": selected.manifest_path.relative_to(
                    selected.root
                ).as_posix(),
                "accepted_model": model,
                "model_inputs": None,
                "alias_issues": [],
            },
            orchestrator=compiler,
        )
        assert (
            compiled["structure"]["project"]["sha256"]
            == selected.manifest_sha256
        )
        assert (
            compiler.worker_runs()["latest"][0]["kind"] == "structure_refresh"
        )
        receipt = client.publish_formal_rebuild(job, submission.binding, model)
        assert len(calls) == 1 and calls[0][1] == receipt
        assert rebounds == [updated.structure_snapshot]
        assert client._model_pin == candidate_inputs.model_generation
        assert (
            client._recover_formal_publication(replace(job, digest="0" * 64))
            is None
        )
        with pytest.raises(backend.StaleProjectionBasis, match="source"):
            client.read_committed_specs(job)
        assert receipt["instance_id"] == selected.instance_id
        assert receipt["catalog_generation"] != prior_catalog
        assert owner.selection == updated and owner._inputs is candidate_inputs
        assert owner._capture.carrier_hashes == capture.carrier_hashes
        assert owner._capture_epoch == prior_epoch + 1
        assert owner._realization_epoch == prior_graph_epoch + 1
        assert pending(writer, selected.instance_id) == []
        assert writer.execute("SELECT count(*) FROM mrt.atoms").fetchone() == (
            1,
        )
    finally:
        owner.close()
