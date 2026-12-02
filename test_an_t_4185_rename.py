"""Executable AN-T-4185 controls on the released Project data roles."""

from dataclasses import replace
from pathlib import PurePosixPath
from unittest.mock import Mock

import pytest
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS import (
    directory_writer,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
    ComponentRename,
    component_rename_plan,
    rename_component_directory,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.directory_writer import (
    ComponentDirectoryGrant,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_rebuild_store import (
    read_formal_rename,
    remember_formal_rename,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__manifests import (
    apply_component_destinations,
)

from test_an_t_4185_rebuild import (
    STRUCTURE,
    database,
    open_database,
    pending,
    publish,
    rebuilds,
    stage,
    transaction,
)

__all__ = ["database"]


def directory_witness(path):
    info = path.stat()
    return f"{info.st_dev}:{info.st_ino}"


def test_restart_after_rename_retries_restage_once_and_rebuilds(
    database,
    tmp_path,
    monkeypatch,
):
    control = PurePosixPath("control")
    source = control / "OLD_C14"
    destination = control / "NEW_C14"
    (tmp_path / source).mkdir(parents=True)
    (tmp_path / source / "pin.md").write_text("Component witness")
    witness = directory_witness(tmp_path / source)
    selection = Mock(
        root=tmp_path,
        instance_id="first",
        manifest_sha256="manifest",
        control_relative=control,
        parameters={
            "project": {
                "component_destinations": {
                    "C14": destination.relative_to(control).as_posix(),
                }
            },
        },
    )
    plan = component_rename_plan(
        selection,
        "C14",
        {"spec_directory": "OLD_C14"},
        {
            "spec_directory": "OLD_C14",
            "intended_spec_directory": "NEW_C14",
            "fields": {"component_id": "C14"},
        },
        witness,
        realization_paths=(PurePosixPath("code/C14"),),
    )
    assert (plan.source, plan.destination) == (source, destination)
    moves = []
    exclusive_rename = directory_writer._rename_exclusive

    def count_move(*args):
        exclusive_rename(*args)
        moves.append(args)

    monkeypatch.setattr(directory_writer, "_rename_exclusive", count_move)

    def rename(value, basis):
        grant = ComponentDirectoryGrant(
            tmp_path,
            "first",
            "manifest",
            "C14",
            source,
            destination,
            basis,
        )
        return rename_component_directory(
            value, basis, grant=grant, selection=selection
        )

    def execute(connection, restage):
        (job,) = pending(connection)
        recorded = read_formal_rename(connection, job.project, job.scope)
        if recorded is None:
            candidate_plan = plan
        else:
            _, old, new, pin, requires_realization, realization_paths, _ = (
                recorded
            )
            candidate_plan = ComponentRename(
                job.project,
                job.scope,
                PurePosixPath(old),
                PurePosixPath(new),
                pin,
                requires_realization,
                tuple(map(PurePosixPath, realization_paths)),
            )

        def remember(key, intent):
            with transaction(connection):
                return remember_formal_rename(connection, key, intent)

        return rebuilds.rebuild_formal(
            job,
            read=lambda wanted: rebuilds.FormalSnapshot(wanted, "before move"),
            build=lambda snapshot: rebuilds.FormalCandidate(
                snapshot.inputs,
                candidate_plan if snapshot.inputs == "before move" else None,
            ),
            publish=lambda key, value, **guards: publish(
                connection, key, value, **guards
            ),
            rename=rename,
            restage=restage,
            remember_rename=remember,
        )

    with open_database(database) as connection:
        stage(connection, [(*STRUCTURE, "old")])
        assert publish(connection, pending(connection)[0], "prior structure")
        stage(connection, [(*STRUCTURE, "new")], basis="2")
        (tmp_path / destination).mkdir()
        (tmp_path / destination / "pin.md").write_text("Occupied")
        with pytest.raises(ValueError, match="source or destination changed"):
            execute(connection, lambda *_: None)
        assert len(moves) == 0
        (tmp_path / destination / "pin.md").unlink()
        (tmp_path / destination).rmdir()
        assert not execute(connection, lambda *_: None)
        assert len(moves) == 1 and not (tmp_path / source).exists()
        assert pending(connection)

    with open_database(database) as connection:

        def restage(
            job,
            receipt,
            *,
            complete,
            payload="new",
            realization=True,
            deferred=False,
            graph_incomplete=False,
        ):
            assert receipt.basis == job.basis
            stage(connection, [(*STRUCTURE, payload)], basis="3")
            if deferred:
                connection.execute(
                    "UPDATE ops.source_generations SET deferred = ['control/NEW_C14/09_archived']"
                )
            (current_job,) = pending(connection)
            connection.execute(
                "INSERT OR REPLACE INTO ops.realization_source_generation "
                "VALUES ('realization', 'realization', 'first', 'first', 'model', ['.'], ?)",
                [["code/C14"] if graph_incomplete else []],
            )
            return rebuilds.RenameRestage(
                rebuilds.FormalSnapshot(current_job, "after move"),
                receipt,
                complete,
                directory_witness(tmp_path / destination),
                "C14",
                "realization" if realization else None,
                realization,
            )

        assert not execute(
            connection, lambda *args: restage(*args, complete=False)
        )
        assert not execute(
            connection,
            lambda *args: restage(*args, complete=True, realization=False),
        )
        assert not execute(
            connection,
            lambda *args: restage(*args, complete=True, deferred=True),
        )
        assert not execute(
            connection,
            lambda *args: restage(*args, complete=True, graph_incomplete=True),
        )
        assert not execute(
            connection,
            lambda *args: restage(*args, complete=True, payload="newer"),
        )
        assert connection.execute(
            "SELECT value FROM fixture_output"
        ).fetchall() == [("prior structure",)]
        stage(connection, [(*STRUCTURE, "new")], basis="4")
        assert execute(connection, lambda *args: restage(*args, complete=True))
        assert len(moves) == 1
        assert pending(connection) == []
        assert read_formal_rename(connection, "first", "C14") is None
        assert connection.execute(
            "SELECT value FROM fixture_output"
        ).fetchall() == [("after move",)]


def test_component_grant_checks_project_and_both_paths(tmp_path):
    control = PurePosixPath("control")
    source = control / "OLD_C14"
    destination = control / "alias" / "NEW_C14"
    (tmp_path / source).mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / control / "alias").symlink_to(outside)
    basis = ("source", "catalog")
    plan = ComponentRename(
        "first",
        "C14",
        source,
        destination,
        directory_witness(tmp_path / source),
    )
    selection = Mock(
        root=tmp_path,
        instance_id="first",
        manifest_sha256="manifest",
        control_relative=control,
        parameters={
            "project": {
                "component_destinations": {
                    "C14": destination.relative_to(control).as_posix(),
                }
            },
        },
    )
    grant = ComponentDirectoryGrant(
        tmp_path, "first", "manifest", "C14", source, destination, basis
    )
    for invalid in (
        replace(grant, project="second"),
        replace(grant, manifest_sha256="different"),
        replace(grant, destination=control / "OTHER_C14"),
        replace(grant, source=control / "OTHER_C14"),
        replace(grant, basis=("other", "catalog")),
    ):
        with pytest.raises(ValueError, match="grant differs"):
            rename_component_directory(
                plan, basis, grant=invalid, selection=selection
            )
    with pytest.raises(ValueError, match="lacks admitted Project authority"):
        rename_component_directory(
            plan,
            basis,
            grant=grant,
            selection=Mock(
                root=selection.root,
                instance_id=selection.instance_id,
                manifest_sha256=selection.manifest_sha256,
                control_relative=selection.control_relative,
                parameters={},
            ),
        )
    with pytest.raises(OSError):
        rename_component_directory(
            plan, basis, grant=grant, selection=selection
        )
    assert (tmp_path / source).is_dir()
    assert list(outside.iterdir()) == []


def test_same_device_mount_alias_is_denied(tmp_path, monkeypatch):
    from os import fstat

    control = PurePosixPath("control")
    source = control / "OLD_C14"
    destination = control / "alias" / "NEW_C14"
    (tmp_path / source).mkdir(parents=True)
    (tmp_path / destination.parent).mkdir()
    alias_inode = (tmp_path / destination.parent).stat().st_ino
    monkeypatch.setattr(
        directory_writer,
        "_mount_id",
        lambda fd: "alias" if fstat(fd).st_ino == alias_inode else "project",
    )
    basis = ("source", "catalog")
    plan = ComponentRename(
        "first",
        "C14",
        source,
        destination,
        directory_witness(tmp_path / source),
    )
    selection = Mock(
        root=tmp_path,
        instance_id="first",
        manifest_sha256="manifest",
        control_relative=control,
        parameters={
            "project": {
                "component_destinations": {
                    "C14": destination.relative_to(control).as_posix(),
                }
            },
        },
    )
    grant = ComponentDirectoryGrant(
        tmp_path, "first", "manifest", "C14", source, destination, basis
    )
    with pytest.raises(ValueError, match="crosses a mount"):
        rename_component_directory(
            plan, basis, grant=grant, selection=selection
        )
    assert (tmp_path / source).is_dir() and not (
        tmp_path / destination
    ).exists()


def test_directory_collision_after_preflight_never_overwrites(
    tmp_path, monkeypatch
):
    control = PurePosixPath("control")
    source, destination = control / "OLD_C14", control / "NEW_C14"
    (tmp_path / source).mkdir(parents=True)
    basis = ("source", "catalog")
    plan = ComponentRename(
        "first",
        "C14",
        source,
        destination,
        directory_witness(tmp_path / source),
    )
    selection = Mock(
        root=tmp_path,
        instance_id="first",
        manifest_sha256="manifest",
        control_relative=control,
        parameters={
            "project": {
                "component_destinations": {
                    "C14": destination.relative_to(control).as_posix(),
                }
            },
        },
    )
    grant = ComponentDirectoryGrant(
        tmp_path, "first", "manifest", "C14", source, destination, basis
    )
    exclusive_rename = directory_writer._rename_exclusive

    def race(*args):
        (tmp_path / destination).mkdir()
        exclusive_rename(*args)

    monkeypatch.setattr(directory_writer, "_rename_exclusive", race)
    with pytest.raises(FileExistsError):
        rename_component_directory(
            plan, basis, grant=grant, selection=selection
        )
    assert directory_witness(tmp_path / source) == plan.witness
    assert (tmp_path / destination).is_dir()
    assert directory_witness(tmp_path / destination) != plan.witness


def test_intended_component_destination_is_explicit_and_preserves_the_observation():
    components = {
        "C14": {"spec_directory": "OLD_C14", "fields": {"name": "Unrelated"}}
    }
    apply_component_destinations({}, components)
    assert "intended_spec_directory" not in components["C14"]
    apply_component_destinations(
        {"component_destinations": {"C14": "parent_C01/NEW_C14"}}, components
    )
    assert components["C14"]["spec_directory"] == "OLD_C14"
    assert components["C14"]["intended_spec_directory"] == "parent_C01/NEW_C14"
    for invalid in ("../NEW_C14", "BAD_C15", "/NEW_C14", "parent//NEW_C14"):
        with pytest.raises(ValueError, match="Invalid intended destination"):
            apply_component_destinations(
                {"component_destinations": {"C14": invalid}}, components
            )


def test_kernel_client_restages_project_scopes_and_reads_committed_receipts(
    monkeypatch,
):
    from importlib import import_module
    from threading import RLock

    from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
        ComponentRenameReceipt,
    )

    backend = import_module(
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
        "FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client"
    )
    calls = []
    client = Mock(
        selection=Mock(instance_id="project"),
        _interface_lock=RLock(),
        database_socket="local",
        _reconcile_atom_events=lambda events: calls.append(("atoms", events)),
        _publish_watched_graph=lambda events, full: calls.append(
            ("graph", events, full)
        ),
    )
    plan = ComponentRename(
        "project",
        "C14",
        PurePosixPath("control/OLD_C14"),
        PurePosixPath("control/NEW_C14"),
        "witness",
    )

    def select(query):
        if "int.formal_committed_basis" in query:
            return [["project", "catalog", "atom-next"]]
        assert "ops.realization_source_generation" in query
        return [["graph-next"]]

    monkeypatch.setattr(
        backend,
        "KernelRead",
        lambda *args, **kwargs: Mock(select=select),
    )
    stage = backend.KernelClient.restage_formal_rename
    receipt = ComponentRenameReceipt(plan, ("atom-old", "catalog"))
    assert stage(client, receipt) == (("atom-next", "catalog"), "graph-next")
    rename = [
        {
            "operation": "rename",
            "old_path": "control/OLD_C14",
            "new_path": "control/NEW_C14",
        }
    ]
    assert calls == [("atoms", rename), ("graph", rename, True)]
    with pytest.raises(backend.StaleProjectionBasis, match="did not advance"):
        stage(client, ComponentRenameReceipt(plan, ("atom-next", "catalog")))
