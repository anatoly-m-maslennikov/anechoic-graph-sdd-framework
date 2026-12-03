"""Exercise ingested Model compilation through the compiler CLI."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ._model_ingestion_fixture import (
    ModelIngestionFixture,
    compile_model,
    project,
)


class ModelIngestionTests(ModelIngestionFixture):
    def test_incompatible_matching_asset_stops(self):
        with TemporaryDirectory() as tmp:
            root, digest, inputs = self.prepare(tmp)
            first = Path(tmp) / "first"
            result = compile_model(root, digest, first, inputs)
            self.assertEqual(0, result.returncode, result.stderr)
            original = (first / "model.json").read_bytes()
            accepted = json.loads(original)
            accepted["class_modules"]["MissingModelType"] = next(
                iter(accepted["class_modules"].values())
            )
            second = Path(tmp) / "second"
            result = compile_model(
                root, digest, second, {**inputs, "accepted_model": accepted}
            )
            self.assertNotEqual(0, result.returncode)
            failure = json.loads(result.stderr)
            self.assertIn("MissingModelType", failure["error"]["message"])
            self.assertEqual(1, len(failure["model_diagnostics"]))
            self.assertEqual([], list(second.iterdir()))
            self.assertEqual(original, (first / "model.json").read_bytes())

    def test_compile_failure_does_not_restore_another_model(self):
        with TemporaryDirectory() as tmp:
            root, digest, inputs = self.prepare(tmp)
            first = Path(tmp) / "first"
            result = compile_model(root, digest, first, inputs)
            self.assertEqual(0, result.returncode, result.stderr)
            accepted = json.loads((first / "model.json").read_bytes())
            second = Path(tmp) / "second"
            result = compile_model(
                root,
                digest,
                second,
                {**inputs, "has_c9": True, "accepted_model": accepted},
            )
            self.assertNotEqual(0, result.returncode)
            failure = json.loads(result.stderr)
            self.assertIn("No active Model Claims", failure["error"]["message"])
            self.assertEqual(1, len(failure["model_diagnostics"]))
            self.assertEqual([], list(second.iterdir()))

    def test_invalid_envelope_rejected(self):
        with TemporaryDirectory() as tmp:
            root, digest = project(tmp)
            result = compile_model(
                root, digest, Path(tmp) / "stage", {"rows": []}
            )
            self.assertNotEqual(0, result.returncode)
            self.assertEqual(
                [], json.loads(result.stderr)["model_diagnostics"]
            )
