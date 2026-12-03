"""Check actual C66 rename and C45 restage with fixture callbacks."""

from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from threading import RLock
from unittest import TestCase
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
    ComponentRename,
    ComponentRenameReceipt,
    component_rename_plan,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.directory_writer import (
    _rename_exclusive,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.formal_rebuilds import (
    FormalCandidate,
    FormalSnapshot,
    RenameRestage,
    read_committed_jobs,
    rebuild_formal,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared import (
    Orchestrator,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client import (
    KernelClient,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
)

_WRITER = "FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.directory_writer"


_KERNEL_READ = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client.KernelRead"
)


def directory_witness(path):
    info = path.stat()
    return f"{info.st_dev}:{info.st_ino}"


def rename_fixture(root, control, source, destination):
    witness = directory_witness(root / source)
    selection = Mock(
        root=root,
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
    return plan, selection


def rebuild_attempt(plan, rename, transport):
    def execute(job, restage):
        return rebuild_formal(
            job,
            read=lambda wanted: FormalSnapshot(wanted, "before move"),
            build=lambda snapshot: FormalCandidate(
                snapshot.inputs,
                plan if snapshot.inputs == "before move" else None,
            ),
            publish=transport.publish,
            rename=rename,
            restage=restage,
            remember_rename=transport.remember,
        )

    return execute


class FormalRenameRestartTests(TestCase):
    def test_restart_after_rename_retries_restage_once_and_rebuilds(self):
        tmp_path = Path(self.enterContext(TemporaryDirectory()))
        plan, selection, moves = self._rename_fixture(tmp_path)
        owner = Orchestrator()

        def rename(value, basis):
            return owner.rename_component(value, basis, selection)

        reader = Mock(instance_id="first")
        reader.select.return_value = [
            ["first", "structure_refresh", "C14", "new", "2", "bootstrap"]
        ]
        (before,) = read_committed_jobs(reader)
        transport = Mock()
        transport.remember.return_value = True
        transport.publish.return_value = True

        execute = rebuild_attempt(plan, rename, transport)
        self._verify_interrupted_move(
            execute, before, tmp_path, plan, moves, transport
        )

        _, recorded_plan = transport.remember.call_args.args
        restarted = Orchestrator()

        def rename_after_restart(value, basis):
            return restarted.rename_component(value, basis, selection)

        execute = rebuild_attempt(
            recorded_plan, rename_after_restart, transport
        )
        self._verify_restage(execute, reader, tmp_path, plan, transport)
        assert len(moves) == 1

    def _rename_fixture(self, tmp_path):
        control = PurePosixPath("control")
        source = control / "OLD_C14"
        destination = control / "NEW_C14"
        (tmp_path / source).mkdir(parents=True)
        (tmp_path / source / "pin.md").write_text("Component witness")
        plan, selection = rename_fixture(
            tmp_path, control, source, destination
        )
        assert (plan.source, plan.destination) == (source, destination)
        moves = []

        def count_move(*args):
            _rename_exclusive(*args)
            moves.append(args)

        self.enterContext(patch(_WRITER + "._rename_exclusive", count_move))
        return plan, selection, moves

    def _verify_interrupted_move(
        self, execute, before, tmp_path, plan, moves, transport
    ):
        source, destination = plan.source, plan.destination
        (tmp_path / destination).mkdir()
        (tmp_path / destination / "pin.md").write_text("Occupied")
        with self.assertRaisesRegex(
            ValueError, "source or destination changed"
        ):
            execute(before, lambda *_: None)
        assert not moves
        (tmp_path / destination / "pin.md").unlink()
        (tmp_path / destination).rmdir()
        assert not execute(before, lambda *_: None)
        assert len(moves) == 1 and not (tmp_path / source).exists()
        transport.remember.assert_called_with(before, plan)
        transport.publish.assert_not_called()

    def _verify_restage(self, execute, reader, root, plan, transport):
        reader.select.return_value[0][4] = "3"
        (current,) = read_committed_jobs(reader)
        receipt = ComponentRenameReceipt(plan, current.basis)

        def staged(job, result, *, complete=True, generation="realization"):
            assert result == receipt
            return RenameRestage(
                FormalSnapshot(job, "after move"),
                result,
                complete,
                directory_witness(root / plan.destination),
                "C14",
                generation,
                bool(generation),
            )

        assert not execute(
            current, lambda job, result: staged(job, result, complete=False)
        )
        assert not execute(
            current, lambda job, result: staged(job, result, generation=None)
        )
        reader.select.return_value[0][3] = "newer"
        (changed,) = read_committed_jobs(reader)
        assert not execute(current, lambda _, result: staged(changed, result))
        transport.publish.assert_not_called()
        assert execute(current, staged)
        transport.publish.assert_called_once_with(
            current, "after move", realization_generation="realization"
        )

    def test_kernel_client_restages_project_scopes_and_reads_committed_receipts(
        self,
    ):
        calls = []
        client = Mock(
            selection=Mock(instance_id="project"),
            _interface_lock=RLock(),
            database_socket="local",
            _reconcile_atom_events=lambda events: calls.append(
                ("atoms", events)
            ),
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

        self.enterContext(
            patch(_KERNEL_READ, lambda *args, **kwargs: Mock(select=select))
        )
        stage = KernelClient.restage_formal_rename
        receipt = ComponentRenameReceipt(plan, ("atom-old", "catalog"))
        assert stage(client, receipt) == (
            ("atom-next", "catalog"),
            "graph-next",
        )
        rename = [
            {
                "operation": "rename",
                "old_path": "control/OLD_C14",
                "new_path": "control/NEW_C14",
            }
        ]
        assert calls == [("atoms", rename), ("graph", rename, True)]
        with self.assertRaisesRegex(StaleProjectionBasis, "did not advance"):
            stage(
                client, ComponentRenameReceipt(plan, ("atom-next", "catalog"))
            )
