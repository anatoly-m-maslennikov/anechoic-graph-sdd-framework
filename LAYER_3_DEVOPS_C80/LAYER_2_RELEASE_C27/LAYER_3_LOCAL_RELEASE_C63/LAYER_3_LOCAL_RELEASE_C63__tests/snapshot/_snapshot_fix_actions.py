"""Shared fixture actions for snapshot release fix-cycle tests."""

import json
from unittest.mock import patch

from LAYER_2_RUNTIME_IMAGES_C81.LAYER_2_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)
from LAYER_3_LOCAL_RELEASE_C63.LAYER_3_LOCAL_RELEASE_C63__shared import (
    SnapshotReleaseRun,
    test_environment as gate_environment,
)

_CANARY = "verify candidate canary"


class SnapshotFixActions:
    @property
    def state(self):
        return self.runtime / "simple_local_release/runs/snapshot/state.json"

    def journal(self):
        return json.loads(self.state.read_text())

    def fix(self, path, content):
        file = self.source / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)
        self.git(self.source, "add", "--", path.as_posix())
        self.git(self.source, "commit", "-qm", f"Fix {path.name}")
        self.source_revision = self.git(
            self.source, "rev-parse", "HEAD"
        ).strip()
        return self.source_revision

    def attempt(
        self, failed_phase=None, *, resume=True, functional_suite=None
    ):
        self.calls.clear()
        self.fail_phase = failed_phase
        return self.release(resume=resume, functional_suite=functional_suite)

    def stop_before_claim(self, *, functional_suite=None):
        with patch.object(
            SnapshotReleaseRun,
            "_before_delivery",
            side_effect=LocalReleaseError("stop before claim"),
        ):
            result = self.attempt(
                resume=False, functional_suite=functional_suite
            )
        self.assertEqual("stop before claim", result["error"], result)
        self.assertNotIn("delivery", self.journal())

    def schema_one(self):
        journal = self.journal()
        journal.update(
            schema=1, inputs=[self.source_revision, list(gate_environment())]
        )
        for field in (
            "functional_suite",
            "test_gates",
            "proofs",
            "canary_inputs",
            "dev_canary_inputs",
            "accepted_source_sha",
            "build_source_sha",
        ):
            journal.pop(field, None)
        journal["done"] = [
            phase
            for phase in journal["done"]
            if phase not in {_CANARY, "dev e2e canary"}
        ]
        self.state.write_text(json.dumps(journal))

    def test_live_atom_edits_keep_running_and_completed_gates_valid(self):
        native = self.native_sources[0]
        run_tests = SnapshotReleaseRun._run_tests

        def edit_during_gate(run, phase, **options):
            result = run_tests(run, phase, **options)
            if phase in {"dev e2e canary", _CANARY}:
                native.write_text(native.read_text() + f"\nEdit in {phase}.\n")
            return result

        with patch.object(SnapshotReleaseRun, "_run_tests", edit_during_gate):
            self.stop_before_claim()
        original = self.journal()
        for key, phase in (
            ("dev_canary_inputs", "dev e2e canary"),
            ("canary_inputs", _CANARY),
        ):
            original[key]["target"] = "a" * 64
            original["proofs"][phase]["inputs"]["target"] = original[key]
        self.state.write_text(json.dumps(original))
        authored = native.read_text() + "\nEdit after smoke.\n"
        native.write_text(authored)

        result = self.attempt()

        self.assertEqual("completed", result["outcome"], result)
        self.assertEqual([], self.phases())
        self.assertEqual(original["proofs"], self.journal()["proofs"])
        self.assertEqual(authored, native.read_text())

    def test_failed_startup_keeps_its_bounded_diagnostics_after_resume(self):
        error = LocalReleaseError("fixture startup failure")
        error.add_note("Local Release startup diagnostics: " + "x" * 5000)
        error.add_note("not a startup diagnostic")
        self.start_container.side_effect = error
        failed = self.attempt(resume=False)
        self.assertEqual("start_mcp", failed["failed_step"], failed)
        observed = failed["diagnostics"]
        self.assertEqual([4096], [len(item) for item in observed])
        self.start_container.side_effect = None

        completed = self.attempt()

        self.assertEqual("completed", completed["outcome"], completed)
        self.assertEqual([], self.phases())
        history = completed["evidence"]["failed_attempts"]
        self.assertEqual(
            (self.source_revision, observed),
            (history[0]["source_sha"], history[0]["diagnostics"]),
        )
