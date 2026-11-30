"""Check the Kernel's handling of an unconfirmed lifecycle write."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import RLock
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
    NativeQueryOwner,
)


class LifecycleWorkerBoundaryTest(TestCase):
    def test_lost_outcome_makes_the_projection_unavailable(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        structure = root / "structure.json"
        structure.write_text("{}")
        owner = SimpleNamespace(
            selection=SimpleNamespace(
                root=root,
                control_relative=Path("_anechoic_project"),
                manifest_path=root / "manifest.md",
                manifest_sha256="a" * 64,
                project_prefix="AN",
                structure_snapshot=structure,
            ),
            _inputs=SimpleNamespace(
                model_generation=(str(root), "b" * 64, "c" * 64),
                ticket_labels=(),
            ),
            _capture=object(),
        )
        store = SimpleNamespace(_available=True, _lock=RLock())
        with (
            patch(
                f"{NativeQueryOwner.__module__}._worker_outcome",
                side_effect=RuntimeError("worker disconnected"),
            ) as worker,
            redirect_stderr(StringIO()),
        ):
            outcome = NativeQueryOwner._project_spec(
                owner, store, "atom_lifecycle_create_draft", {}, "7"
            )
        worker.assert_called_once()
        context = worker.call_args.args[0]["lifecycle_context"]
        self.assertEqual([], context["carriers"])
        self.assertEqual({"S": "7"}, context["max_numbers"])
        self.assertEqual("effect_uncertain", outcome["errors"][0]["code"])
        self.assertFalse(store._available)
        self.assertIsNone(owner._capture)
