"""Check the Kernel's handling of an unconfirmed lifecycle write."""

from pathlib import Path
from tempfile import TemporaryDirectory
from threading import RLock
from unittest import TestCase
from unittest.mock import NonCallableMock

from ..kernel_runtime.query_services.query_services__shared import (
    native_service_owner,
)


class LifecycleWorkerBoundaryTest(TestCase):
    def test_lost_outcome_makes_the_projection_unavailable(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        structure = root / "structure.json"
        structure.write_text("{}")
        owner = NonCallableMock(
            _interface_lock=RLock(),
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
        owner._owner.return_value = store
        owner._manifest_needs_reload.return_value = False
        owner._projection_selection = owner.selection
        request, records = (
            native_service_owner.NativeQueryOwner.prepare_lifecycle(
                owner,
                "atom_lifecycle_create_draft",
                {"newAtom": {"template": "axiom", "lens": "SPEC"}},
            )
        )
        self.assertIsNone(records)
        outcome = native_service_owner.NativeQueryOwner.complete_lifecycle(
            owner, None
        )
        self.assertEqual("7", request["retained_capture"]["spec_number"])
        self.assertEqual("effect_uncertain", outcome["errors"][0]["code"])
        self.assertFalse(store._available)
        self.assertIsNone(owner._capture)
