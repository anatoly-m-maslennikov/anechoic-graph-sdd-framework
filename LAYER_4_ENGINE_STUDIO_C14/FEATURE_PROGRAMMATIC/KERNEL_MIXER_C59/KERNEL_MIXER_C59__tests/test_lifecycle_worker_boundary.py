"""Check the Kernel's handling of an unconfirmed lifecycle write."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import RLock
from unittest import TestCase
from unittest.mock import NonCallableMock, patch

from ..kernel_runtime.query_services.query_services__shared import (
    native_service_owner,
)


class LifecycleWorkerBoundaryTest(TestCase):
    def test_lost_outcome_makes_the_projection_unavailable(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        structure = root / "structure.json"
        structure.write_text("{}")
        owner = NonCallableMock(
            selection=NonCallableMock(
                root=root,
                control_relative=Path("_anechoic_project"),
                manifest_path=root / "manifest.md",
                manifest_ref="AN-S-1@1",
                manifest_sha256="a" * 64,
                project_prefix="AN",
                parameters={},
                structure_snapshot=structure,
            ),
            _inputs=NonCallableMock(
                model_generation=(str(root), "b" * 64, "c" * 64),
                ticket_labels=(),
            ),
            _capture=NonCallableMock(ingestion_issues=[]),
        )
        store = NonCallableMock(
            _available=True,
            _lock=RLock(),
            lifecycle_last_id=lambda _: "AN-S-7",
        )
        with (
            patch(
                f"{native_service_owner.NativeQueryOwner.__module__}._worker_outcome",
                side_effect=RuntimeError("worker disconnected"),
            ) as worker,
            redirect_stderr(StringIO()),
        ):
            outcome = (
                native_service_owner.NativeQueryOwner._run_lifecycle_worker(
                    owner,
                    store,
                    "atom_lifecycle_create_draft",
                    {"newAtom": {"template": "axiom", "lens": "SPEC"}},
                    reuse_capture=True,
                )
            )
        worker.assert_called_once()
        request, records = worker.call_args.args
        self.assertIsNone(records)
        self.assertEqual("7", request["retained_capture"]["spec_number"])
        self.assertEqual("effect_uncertain", outcome["errors"][0]["code"])
        self.assertFalse(store._available)
        self.assertIsNone(owner._capture)
