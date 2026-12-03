"""Exercise ingested Model compilation through the compiler CLI."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ._model_ingestion_fixture import (
    ModelIngestionFixture,
    compile_model,
    compile_structure,
    model_args,
    model_ingestion,
)


class ModelIngestionTests(ModelIngestionFixture):
    def test_candidate_admission_failure_stops(self):
        with TemporaryDirectory() as tmp:
            root, digest, inputs = self.prepare(tmp)
            stage = (Path(tmp) / "stage").resolve()
            stage.mkdir()
            with patch.object(
                model_ingestion,
                "open_admitted_model",
                side_effect=OSError("candidate admission failed"),
            ) as admission:
                failure = model_ingestion.compile_ingested(
                    model_args(stage, root, digest), inputs, compile_structure
                )
            admission.assert_called_once()
            self.assertIn("candidate admission failed", failure["error"]["message"])
            self.assertEqual(1, len(failure["model_diagnostics"]))
            self.assertEqual([], list(stage.iterdir()))

    def test_structure_failure_stops(self):
        with TemporaryDirectory() as tmp:
            root, digest, inputs = self.prepare(tmp)
            stage = (Path(tmp) / "stage").resolve()
            stage.mkdir()
            with patch.object(
                model_ingestion,
                "_structure",
                side_effect=ValueError("Structure failed"),
            ) as structure:
                failure = model_ingestion.compile_ingested(
                    model_args(stage, root, digest), inputs, compile_structure
                )
            structure.assert_called_once()
            self.assertEqual("Structure failed", failure["error"]["message"])
            self.assertEqual(1, len(failure["model_diagnostics"]))
            self.assertEqual([], list(stage.iterdir()))

    def test_identical_inputs_reuse_and_force_rebuild(self):
        with TemporaryDirectory() as tmp:
            root, digest, inputs = self.prepare(tmp)
            first = Path(tmp) / "first"
            result = compile_model(root, digest, first, inputs)
            self.assertEqual(0, result.returncode, result.stderr)
            accepted = json.loads((first / "model.json").read_text())
            self.assertIn("model_inputs_sha256", accepted)
            stage = (Path(tmp) / "second").resolve()
            stage.mkdir()
            args = model_args(stage, root, digest)
            with patch.object(
                model_ingestion,
                "write_model_records",
                wraps=model_ingestion.write_model_records,
            ) as compile_records:
                outcome = model_ingestion.compile_ingested(
                    args,
                    {**inputs, "accepted_model": accepted},
                    compile_structure,
                )
                self.assertNotIn("error", outcome)
                compile_records.assert_not_called()
                self.assertIn("structure", outcome)
                args.generation = (Path(tmp) / "third").resolve()
                args.generation.mkdir()
                outcome = model_ingestion.compile_ingested(
                    args,
                    {
                        **inputs,
                        "accepted_model": accepted,
                        "force_rebuild": True,
                    },
                    compile_structure,
                )
                self.assertNotIn("error", outcome)
                compile_records.assert_called_once()

    def test_changed_compiler_fingerprint_rebuilds_identical_rows(self):
        with TemporaryDirectory() as tmp:
            root, digest, inputs = self.prepare(tmp)
            first = Path(tmp) / "first"
            result = compile_model(root, digest, first, inputs)
            self.assertEqual(0, result.returncode, result.stderr)
            accepted = json.loads((first / "model.json").read_text())
            second = Path(tmp) / "second"
            result = compile_model(
                root,
                digest,
                second,
                {
                    **inputs,
                    "accepted_model": accepted,
                    "compiler_sha256": "b" * 64,
                },
            )
            self.assertEqual(0, result.returncode, result.stderr)
            rebuilt = json.loads((second / "model.json").read_text())
            self.assertNotEqual(
                accepted["model_inputs_sha256"], rebuilt["model_inputs_sha256"]
            )
