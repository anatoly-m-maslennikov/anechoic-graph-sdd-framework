"""Executable AN-T-4185 controls on the released Project data roles."""

from argparse import Namespace
from contextlib import contextmanager
import json
from dataclasses import replace
from hashlib import sha256
from importlib import import_module
from io import BytesIO
from os import environ
from pathlib import Path
from shutil import copytree
from threading import RLock
from unittest.mock import Mock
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
        return replace(project, structure_snapshot=path)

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


@pytest.mark.parametrize("wrong_receipt", [False, True])
def test_native_owner_keeps_prior_binding_on_rollback(
    project, accepted, monkeypatch, wrong_receipt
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
        binding_module = import_module(
            "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime."
            "formal_binding_publication"
        )
        with monkeypatch.context() as patch:
            replace_projection = Mock(
                side_effect=AssertionError("stale replacement")
            )
            patch.setattr(binding_module, "project_native", replace_projection)
            stale = replace(job, digest="0" * 64)
            assert (
                publish_formal_binding(
                    owner,
                    stale,
                    updated,
                    candidate_inputs,
                    capture,
                    lambda *_: True,
                )
                is None
            )
            replace_projection.assert_not_called()
        assert pending(writer, selected.instance_id) == [job]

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
        reader = Mock(
            instance_id=selected.instance_id,
            select=lambda sql: writer.execute(sql).fetchall(),
        )
        monkeypatch.setattr(backend, "KernelRead", lambda *a, **kw: reader)
        monkeypatch.setattr(
            backend,
            "SourceProviders",
            lambda *a: Mock(close=lambda: None),
        )
        rebounds = []
        calls = []

        @contextmanager
        def prepare_upload(submitted, **_):
            assert not client._interface_lock._is_owned()
            yield submitted

        def interrupted_reply(path, submitted):
            assert client._interface_lock._is_owned()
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
            if wrong_receipt:
                return {**receipt, "catalog_generation": prior_catalog}
            raise httpx2.ReadError("Reply lost after commit")

        client = backend.KernelClient.__new__(backend.KernelClient)
        client.selection = selected
        client.database_socket = "fixture"
        client._interface_lock = RLock()
        client._model_pin = prior_inputs.model_generation
        client._staged_capture = prepare_upload
        client._send_capture = interrupted_reply
        client._source = Mock(rebind_structure=rebounds.append)
        assert client._recover_formal_publication(job, "0" * 64) is None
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
        if wrong_receipt:
            with pytest.raises(
                backend.WorkbenchUnavailableError, match="receipt differs"
            ):
                client.publish_formal_rebuild(job, submission.binding, model)
            assert rebounds == []
            assert client._model_pin == prior_inputs.model_generation

            def stale_request(*_):
                raise backend.StaleProjectionBasis("Job has already committed")

            client._send_capture = stale_request
            with pytest.raises(backend.StaleProjectionBasis):
                client.publish_formal_rebuild(job, submission.binding, model)
            assert len(calls) == 1
            assert rebounds == []
            return
        receipt = client.publish_formal_rebuild(job, submission.binding, model)
        assert len(calls) == 1 and calls[0][1] == receipt
        assert rebounds == [updated.structure_snapshot]
        assert client._model_pin == candidate_inputs.model_generation
        assert (
            client._recover_formal_publication(
                replace(job, digest="0" * 64), receipt["catalog_generation"]
            )
            is None
        )
        with pytest.raises(backend.StaleProjectionBasis, match="source"):
            client.read_committed_specs(job)
        assert receipt["instance_id"] == selected.instance_id
        assert receipt["catalog_generation"] != prior_catalog
        assert client._recover_formal_publication(job, prior_catalog) is None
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


@pytest.mark.parametrize("move", [False, True])
def test_graph_enabled_kernel_recovers_lost_formal_reply(
    project, accepted, monkeypatch, move
):
    from contextlib import ExitStack
    from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import (
        KernelRead,
    )

    _, stage, result, descriptor = accepted
    backend = import_module(
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
        "FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client"
    )
    if move:
        source_path, destination_path = _graph_rename_fixture(project)
    with ExitStack() as stack:
        model = stack.enter_context(open_serialized_model(descriptor))
        selected = resolve_native_project(
            project.root,
            project.control_root.name,
            validate_manifest=model.validate_manifest,
        )
        if move:
            result = _compile_graph_fixture(selected, model)
        args = Namespace(
            project_root=str(selected.root),
            control_root=selected.control_relative.as_posix(),
            instance_id=selected.instance_id,
            manifest_sha256=selected.manifest_sha256,
            host_project_root=None,
            default_workbench_storage="memory",
            default_journal_storage=None,
        )
        generations = selected.root / ".anechoic_tmp" / "manifest_runtime"
        initial, updated = [
            _graph_candidate(
                generations / name, stage, selected, result, model
            )
            for name in ("first", "second")
        ]
        orchestrator = backend.Orchestrator()
        stack.callback(orchestrator.stop)
        client = stack.enter_context(
            backend._open_kernel(args, initial, model, orchestrator)
        )
        reader = KernelRead(client.database_socket, selected.instance_id)
        (source, catalog) = reader.select(
            "SELECT source_generation, catalog_generation FROM int.formal_committed_basis"
        )[0]
        scope = ("structure_refresh", "C14") if move else MODEL
        client.sql_writer.execute(
            [
                {
                    "sql": "INSERT INTO int.formal_rebuild_inputs VALUES (?, ?, ?, ?, ?)",
                    "parameters": [
                        selected.instance_id,
                        *scope,
                        "input",
                        source,
                    ],
                }
            ]
        )
        job = backend.FormalJobBasis(
            project=selected.instance_id,
            rebuilder=scope[0],
            scope=scope[1],
            digest=sha256(b"input").hexdigest(),
            basis=(source, catalog),
        )
        if move:
            basis, realization = _graph_rename_and_restage(
                client,
                reader,
                job,
                selected,
                model,
                source_path,
                destination_path,
            )
            job = job.model_copy(update={"basis": basis})
            compiled = _compile_graph_committed(
                client,
                orchestrator,
                job,
                selected,
                descriptor,
                generations,
            )
            assert (
                compiled["structure"]["components"]["C14"]["spec_directory"]
                == destination_path.name
            )
            updated = _graph_candidate(
                generations / "after-move", stage, selected, compiled, model
            )
        graph = client.write_request(
            "graph_basis", {"events": [], "full": True}
        )["graph"]
        assert graph is not None
        graph["structure_snapshot"] = str(updated.selection.structure_snapshot)
        ((staged_realization,),) = reader.select(
            "SELECT generation::VARCHAR FROM ops.realization_source_generation WHERE scope = 'realization'"
        )
        if move:
            assert realization == staged_realization
            with pytest.raises(ValueError, match="staged Component identity"):
                client.publish_formal_rebuild(
                    job,
                    initial,
                    model,
                    graph={
                        **graph,
                        "structure_snapshot": str(
                            initial.selection.structure_snapshot
                        ),
                    },
                    realization_generation=staged_realization,
                )
            assert reader.select(
                "SELECT catalog_generation FROM int.formal_committed_basis"
            ) == [[catalog]]
            assert reader.select(
                "SELECT scope FROM int.pending_formal_rebuilds"
            ) == [[job.scope]]
        call = client._call
        dropped = []

        def lose_reply(method, path, **kwargs):
            response = call(method, path, **kwargs)
            if path == backend.FORMAL_PUBLICATION_PATH:
                dropped.append(response)
                raise httpx2.ReadError("Formal reply lost")
            return response

        monkeypatch.setattr(client, "_call", lose_reply)
        receipt = client.publish_formal_rebuild(
            job,
            updated,
            model,
            graph=graph,
            realization_generation=staged_realization,
        )
        assert dropped == [receipt]
        assert receipt["catalog_generation"] != catalog
        assert reader.select("SELECT * FROM int.pending_formal_rebuilds") == []
        ((new_realization,),) = reader.select(
            "SELECT generation::VARCHAR FROM ops.realization_source_generation WHERE scope = 'realization'"
        )
        assert new_realization != staged_realization


def _graph_candidate(generation, stage, selected, result, model):
    copytree(stage, generation)
    snapshot = generation / "structure.json"
    structure = result["structure"]
    snapshot.write_text(
        json.dumps(
            {
                **structure,
                "project": {
                    **structure["project"],
                    "purpose": generation.name,
                },
            }
        )
    )
    fingerprint = sha256((generation / "model.json").read_bytes()).hexdigest()
    return KernelBinding(
        selection=replace(selected, structure_snapshot=snapshot),
        model_pin=(str(generation), model.fingerprint, fingerprint),
        relation_types=model.relation_types,
        inverses=model.inverses,
        requires_atom_state=model.requires_atom_state,
        requires_atom_header=model.requires_atom_header,
        requires_manifest_summary=model.declares_summary("Project Manifest"),
        ticket_labels=model.ticket_labels,
        status_domains=model.status_domains,
        realization_options=(None, (), {}),
    )


def _graph_rename_fixture(project):
    from pathlib import PurePosixPath
    from test_an_t_4185_baseline import (
        CANONICAL_BODY,
        COMPONENT,
        LEGACY_COMPONENT,
        model_sources,
    )

    before = PurePosixPath(project.control_root.name, "OLD_C14")
    after = before.with_name("NEW_C14")
    (project.root / before).mkdir()
    (project.root / "code").mkdir()
    (project.root / "code/engine.py").write_text("VALUE = 5\n")
    (project.root / before / "AN-S-2-SPEC--probe.md").write_text(
        model_sources.carrier(identifier="AN-S-2").replace(
            "component: C9", "component: C14"
        )
    )
    folder = project.control_root / "01_TIER_1_ARCHITECTURE"
    folder.mkdir()
    _, header, _ = LEGACY_COMPONENT.split("---", 2)
    (folder / COMPONENT.name).write_text(
        "---"
        + header.replace("tier: 4", "tier: 1")
        + "---\n\n"
        + CANONICAL_BODY
    )
    old = "prefix='AN'))"
    new = "prefix='AN', parameters={'project': {'component_destinations': {'C14': 'NEW_C14'}}}))"
    text = project.manifest_path.read_text()
    assert old in text
    project.manifest_path.write_text(text.replace(old, new))
    return before, after


def _compile_graph_fixture(selection, model):
    from test_an_t_4185_baseline import compile_structure_rows, model_inputs

    inputs = model_inputs(
        selection, capture_native(selection), include_spec_rows=True
    )
    return {
        "structure": compile_structure_rows(
            selection.root,
            selection.control_relative.as_posix(),
            selection.manifest_sha256,
            model,
            inputs["spec_rows"],
            manifest_path=inputs["manifest_path"],
        )
    }


def _graph_rename_and_restage(
    client, reader, job, selection, model, source, destination
):
    from test_an_t_4185_rename import (
        ComponentDirectoryGrant,
        component_rename_plan,
        directory_witness,
        rename_component_directory,
    )

    declaration = _compile_graph_fixture(selection, model)["structure"][
        "components"
    ]["C14"]
    witness = directory_witness(selection.root / source)
    plan = component_rename_plan(
        selection, "C14", declaration, declaration, witness
    )
    assert (plan.source, plan.destination) == (source, destination)
    client.sql_writer.execute(
        [
            {
                "sql": "INSERT INTO ops.formal_component_renames VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                "parameters": [
                    job.project,
                    job.scope,
                    job.digest,
                    source.as_posix(),
                    destination.as_posix(),
                    witness,
                    True,
                    ["code/engine.py"],
                    job.basis[0],
                ],
            }
        ]
    )
    grant = ComponentDirectoryGrant(
        selection.root,
        job.project,
        selection.manifest_sha256,
        job.scope,
        source,
        destination,
        job.basis,
    )
    receipt = rename_component_directory(
        plan, job.basis, grant=grant, selection=selection
    )
    assert (
        rename_component_directory(
            plan, job.basis, grant=grant, selection=selection
        )
        == receipt
    )
    assert not (selection.root / source).exists()
    assert directory_witness(selection.root / destination) == witness
    basis, realization = client.restage_formal_rename(receipt)
    client.sql_writer.execute(
        [
            {
                "sql": "UPDATE int.formal_rebuild_inputs SET source_generation = ? WHERE project = ?",
                "parameters": [basis[0], job.project],
            }
        ]
    )
    rows = client.read_committed_specs(job.model_copy(update={"basis": basis}))
    assert any(
        row["source_path"].startswith(destination.as_posix() + "/")
        for row in rows
    )
    assert not any(
        row["source_path"].startswith(source.as_posix() + "/") for row in rows
    )
    return basis, realization


def _compile_graph_committed(
    client, orchestrator, job, selection, descriptor, parent
):
    runtime = import_module(
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
        "FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.runtime"
    )
    return runtime.compile_committed_generation(
        selection,
        parent / "after-move",
        job.basis,
        {
            "spec_rows": client.read_committed_specs(job),
            "manifest_path": selection.manifest_path.relative_to(
                selection.root
            ).as_posix(),
            "accepted_model": descriptor,
            "model_inputs": None,
            "alias_issues": [],
        },
        orchestrator=orchestrator,
    )


def test_normal_host_detects_formal_carrier_change(project, monkeypatch):
    from time import monotonic, sleep
    from test_an_t_4185_baseline import (
        CANONICAL_BODY,
        COMPONENT,
        LEGACY_COMPONENT,
        model_sources,
    )

    backend = import_module(
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
        "FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client"
    )
    if not (
        environ.get("ANECHOIC_ATOM_WATCHER")
        or environ.get("ANECHOIC_ATOM_INGEST")
    ):
        pytest.skip(
            "An admitted Rust event source is required for this host test"
        )
    folder = project.control_root / "01_TIER_1_ARCHITECTURE"
    folder.mkdir()
    _, header, _ = LEGACY_COMPONENT.split("---", 2)
    carrier = folder / COMPONENT.name
    text = (
        "---"
        + header.replace("tier: 4", "tier: 1")
        + "---\n\n"
        + CANONICAL_BODY
    )
    carrier.write_text(text)
    old = project.control_root / "OLD_C14"
    new = project.control_root / "NEW_C14"
    old.mkdir()
    code = project.root / "code"
    code.mkdir()
    (code / "__init__.py").write_text("VALUE = 1\n")
    (code / "code__spec_bind.yaml").write_text("implements:\n  - AN-S-2@1\n")
    (old / "AN-S-2-SPEC--probe.md").write_text(
        model_sources.carrier(identifier="AN-S-2").replace(
            "component: C9", "component: C14"
        )
    )
    args = Namespace(
        project_root=str(project.root),
        control_root=project.control_root.name,
        instance_id="a" * 64,
        manifest_sha256=project.manifest_sha256,
        host_project_root=None,
        default_workbench_storage="disk",
        default_journal_storage=None,
    )

    def wait_for(read, verify):
        deadline = monotonic() + 25
        while monotonic() < deadline:
            result = read()
            if verify(result):
                return result
            sleep(0.1)
        pytest.fail(f"Host did not reconcile the carrier: {result!r}")

    with backend.kernel_client(args) as client:
        reader = client._formal_host.reader
        applied = "SELECT rebuilder, scope, digest FROM ops.formal_rebuild_applied ORDER BY 1, 2"
        basis = "SELECT source_generation FROM int.formal_committed_basis"
        original = wait_for(
            lambda: reader.select(applied), lambda rows: len(rows) == 3
        )
        assert reader.select(
            "SELECT count(*) FROM ops.formal_publication_receipts"
        ) == [[1]]
        staged_basis = (
            "SELECT DISTINCT source_generation FROM int.formal_rebuild_inputs"
        )
        wait_for(
            lambda: reader.select(staged_basis),
            lambda rows: rows == reader.select(basis),
        )

        def describe_worker():
            return next(
                item["id"]
                for item in client.worker_runs()["latest"]
                if item["kind"] == "formal_inputs"
            )

        description = describe_worker()
        previous = reader.select(basis)
        drafts = old / "01_draft"
        drafts.mkdir()
        (drafts / "AN-S-3@1-draft-SPEC--unrelated.md").write_text(
            model_sources.carrier(identifier="AN-S-3", status="draft").replace(
                "component: C9", "component: C14"
            )
        )
        wait_for(
            lambda: reader.select(basis),
            lambda rows: rows and rows != previous,
        )
        wait_for(
            lambda: reader.select(staged_basis),
            lambda rows: rows == reader.select(basis),
        )
        assert describe_worker() == description
        assert reader.select(applied) == original
        previous = reader.select(basis)
        carrier.write_text(
            text.replace("Provide the engine.", "Run the engine.")
        )
        wait_for(
            lambda: reader.select(basis),
            lambda rows: rows and rows != previous,
        )
        wait_for(
            lambda: reader.select(
                "SELECT DISTINCT source_generation FROM int.formal_rebuild_inputs"
            ),
            lambda rows: rows == reader.select(basis),
        )
        assert reader.select(applied) == original
        carrier.write_text(
            text.replace("name='Engine Studio'", "name='Engine Workshop'")
        )
        wait_for(
            lambda: reader.select(
                "SELECT json_extract_string(fields, '$.name') FROM mrt.project_structure WHERE component_id = 'C14'"
            ),
            lambda rows: rows == [["Engine Workshop"]],
        )
        after = reader.select(applied)
        assert after[:2] == original[:2]
        assert after[2] != original[2]
        ((structure,),) = reader.select(
            "SELECT structure FROM ontology.applicable_model"
        )
        paths = client._formal_host._affected_realization(
            json.loads(structure)["components"]["C14"],
            old.relative_to(project.root),
        )
        assert {path.as_posix() for path in paths} >= {
            "code",
            "code/code__spec_bind.yaml",
        }
        ((previous_catalog,),) = reader.select(
            "SELECT id FROM ontology.applicable_model"
        )

        def interrupted_restage(_):
            raise RuntimeError("Test interruption after the directory effect")

        monkeypatch.setattr(
            client, "restage_formal_rename", interrupted_restage
        )
        manifest = project.manifest_path.read_text()
        project.manifest_path.write_text(
            manifest.replace(
                "prefix='AN'))",
                "prefix='AN', parameters={'project': {'component_destinations': {'C14': 'NEW_C14'}}}))",
            )
        )
        wait_for(new.exists, bool)
        ((witness,),) = reader.select(
            "SELECT witness FROM ops.formal_component_renames"
        )
        assert reader.select("SELECT id FROM ontology.applicable_model") == [
            [previous_catalog]
        ]
        assert not old.exists()

    args.manifest_sha256 = sha256(
        project.manifest_path.read_bytes()
    ).hexdigest()
    with backend.kernel_client(args) as client:
        reader = client._formal_host.reader
        wait_for(
            lambda: reader.select("""
                SELECT json_extract_string(component_extra, '$.spec_directory')
                FROM mrt.project_structure WHERE component_id = 'C14'
            """),
            lambda rows: rows == [["NEW_C14"]],
        )
        assert not old.exists() and (new / "AN-S-2-SPEC--probe.md").is_file()
        info = new.stat()
        assert f"{info.st_dev}:{info.st_ino}" == witness
        assert (
            reader.select("SELECT witness FROM ops.formal_component_renames")
            == []
        )
        project_id, committed = client.wait_formal_ready(previous_catalog, 3)
        assert project_id == args.instance_id
        assert reader.select("SELECT id FROM ontology.applicable_model") == [
            [committed]
        ]

    # A broken carrier present at restart cannot displace the accepted catalog.
    carrier.write_text(
        text.replace("ComponentManifest(", "ComponentManifestBROKEN(")
    )
    args.manifest_sha256 = sha256(
        project.manifest_path.read_bytes()
    ).hexdigest()
    with backend.kernel_client(args) as client:
        reader = client._formal_host.reader
        assert reader.select("SELECT id FROM ontology.applicable_model") == [
            [committed]
        ]
        assert reader.select(
            "SELECT json_extract_string(fields, '$.name') FROM mrt.project_structure WHERE component_id = 'C14'"
        ) == [["Engine Workshop"]]
        project.manifest_path.write_text(manifest)
        carrier.unlink()
        wait_for(
            lambda: reader.select(
                "SELECT component_id FROM mrt.project_structure WHERE component_id = 'C14'"
            ),
            lambda rows: not rows,
        )
        assert (
            reader.select(
                "SELECT digest FROM ops.formal_rebuild_applied WHERE rebuilder = 'structure_refresh' AND scope = 'C14'"
            )
            == []
        )


def test_normal_host_dispatches_committed_model(project):
    from time import monotonic, sleep

    if not (
        environ.get("ANECHOIC_ATOM_WATCHER")
        or environ.get("ANECHOIC_ATOM_INGEST")
    ):
        pytest.skip(
            "An admitted Rust event source is required for this host test"
        )
    backend_name = (
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
        "FEATURE_IWE_CONSOLE_BACKEND"
    )
    backend = import_module(
        backend_name + ".workbench_queries.execution.kernel_client"
    )
    probe = import_module(
        backend_name
        + ".MANIFEST_RUNTIME_C62.MANIFEST_RUNTIME_C62__tests.kernel_probe"
    )
    args = Namespace(
        project_root=str(project.root),
        control_root=project.control_root.name,
        instance_id="b" * 64,
        manifest_sha256=project.manifest_sha256,
        host_project_root=None,
        default_workbench_storage="memory",
        default_journal_storage=None,
    )

    with backend.kernel_client(args) as client:
        sql = """
            SELECT digest FROM ops.formal_rebuild_applied
            WHERE rebuilder = 'model_build' AND scope = 'project'
        """
        reader = client._formal_host.reader

        def wait_for_change(previous):
            deadline = monotonic() + 30
            while monotonic() < deadline:
                rows = reader.select(sql)
                if len(rows) == 1 and rows != previous:
                    return rows
                sleep(0.1)
            pytest.fail(f"Model hash did not advance: {rows!r}")

        initial = wait_for_change([])
        probe.write_reviewed_declarations(project.control_root, Path.cwd())
        current = wait_for_change(initial)
        assert current != initial
        ((model,),) = reader.select(
            "SELECT model FROM ontology.applicable_model"
        )
        assert json.loads(model)["bindings"]["declarations"]
