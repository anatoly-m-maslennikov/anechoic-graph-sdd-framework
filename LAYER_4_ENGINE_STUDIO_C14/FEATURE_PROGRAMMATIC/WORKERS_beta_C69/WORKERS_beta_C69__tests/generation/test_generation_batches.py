from hashlib import sha256
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.WORKERS_beta_C69.generation.generation_batches import (
    _capture_archive,
)
from FEATURE_PROGRAMMATIC.WORKERS_beta_C69.generation.managed_request import (
    _ArchiveCapture,
)
from FEATURE_PROGRAMMATIC.WORKERS_beta_C69.generation import generation_batches

from .._worker_fixtures import generation_fixture


WORKER = [
    sys.executable,
    "-B",
    "-P",
    "-m",
    "FEATURE_PROGRAMMATIC.WORKERS_beta_C69.WORKERS_beta_C69__shared",
]


def _restore_analysis(header, field, rows):
    inputs = header["graph"]["analysis_inputs"]
    if field.startswith("state."):
        target = inputs["state"][field.split(".", 1)[1]]
    else:
        target = inputs[field]
    if isinstance(target, dict):
        target.update(rows)
    else:
        target.extend(rows)


class GenerationBatchTests(unittest.TestCase):
    def test_analysis_inputs_are_split_into_bounded_frames(self):
        inputs = {
            "state": {
                "languages": {f"p{i}.py": "python" for i in range(100)},
                "problems": {},
                "actions": [["action", {"n": i}] for i in range(100)],
                "graph_mode": True,
            },
            "component_paths": {".": "C00"},
            "sizes": {f"p{i}.py": [i, i] for i in range(100)},
            "test_assets": {},
            "bindings": [[f"p{i}", f"S{i}"] for i in range(100)],
        }
        graph = {
            "analysis_pending": True,
            "analysis_inputs": inputs,
            "nodes": [],
        }
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(generation_batches, "_BATCH_TARGET", 256),
            patch.object(generation_batches, "_BATCH_FRAME_LIMIT", 1024),
        ):
            generation_batches._write_generation_batches(
                Path(directory), {"atoms": []}, graph, {}
            )
            lines = (
                (Path(directory) / "generation-batches.jsonl")
                .read_bytes()
                .splitlines()
            )
        self.assertGreater(len(lines), 5)
        self.assertTrue(all(len(line) <= 1024 for line in lines))
        header = json.loads(lines[0])
        for line in lines[1:]:
            section, field, rows = json.loads(line)
            if section == "graph_analysis":
                _restore_analysis(header, field, rows)
            elif section != "carrier_hashes":
                header[section][field].extend(rows)
        self.assertEqual(graph, header["graph"])

    def test_archive_batch_merges_deferred_rows_and_hashes(self):
        # fmt: off
        current = {"atoms": [{"id": "archive"}], "relations": [],
                   "ingestion_issues": [{"code": "a"}]}
        seed = {"snapshot": {"atoms": [{"id": "deferred"}],
                             "relations": [{"id": "edge"}],
                             "ingestion_issues": [{"code": "b"}]},
                "carrier_hashes": {"old": "1"}}
        archive = _ArchiveCapture.model_validate(
            {"roots": [], "endpoints": {}, "seed": seed})
        with tempfile.TemporaryDirectory() as directory:
            with patch(
                "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30."
                "ADAPTERS_C30__shared.prepare_generation_snapshot",
                return_value=(None,
                              lambda _endpoints: (current, {"new": "2"})),
            ):
                result = _capture_archive(
                    {}, archive, True, str(Path(directory).resolve()))
            frames = [json.loads(line) for line in (
                Path(directory) / "generation-batches.jsonl"
            ).read_bytes().splitlines()]
        # fmt: on
        restored = frames.pop(0)
        for section, field, rows in frames:
            if section == "carrier_hashes":
                restored[section].update(rows)
            else:
                restored[section][field].extend(rows)
        self.assertEqual(current, restored["snapshot"])
        self.assertEqual({"old": "1", "new": "2"}, restored["carrier_hashes"])
        self.assertEqual(2, len(restored["snapshot"]["atoms"]))
        self.assertEqual(2, len(restored["snapshot"]["ingestion_issues"]))
        canonical = json.dumps(
            current, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
        self.assertEqual(
            sha256(canonical).hexdigest(), result["snapshot_sha256"]
        )

    def test_managed_full_batch_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            binding, output, _ = generation_fixture(directory)
            plain_output = output.parent / "plain"
            plain_output.mkdir()

            def run(destination, batch):
                request = {
                    "binding": binding,
                    "reuse": None,
                    "batch_full": batch,
                }
                result = subprocess.run(
                    [*WORKER, "--generation-dir", str(destination)],
                    input=json.dumps(request),
                    text=True,
                    capture_output=True,
                    timeout=120,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                return json.loads(result.stdout)

            plain = run(plain_output, False)
            batched = run(output, True)
            raw = (output / "generation-batches.jsonl").read_bytes()
            self.assertTrue(raw.endswith(b"\n"))
            self.assertEqual(
                {"sha256": sha256(raw).hexdigest(), "bytes": len(raw)},
                batched.pop("batch_artifact"),
            )
            lines = raw.splitlines(keepends=True)
            self.assertTrue(
                all(len(line) <= 10 * 1024 * 1024 for line in lines)
            )
            frames = [json.loads(line) for line in lines]
            restored = frames.pop(0)
            for section, field, rows in frames:
                if section == "carrier_hashes":
                    self.assertEqual("", field)
                    restored[section].update(rows)
                elif section == "graph_analysis":
                    _restore_analysis(restored, field, rows)
                else:
                    restored[section][field].extend(rows)
            for key in ("snapshot", "graph", "carrier_hashes"):
                self.assertEqual(plain.pop(key), restored[key])
            self.assertEqual(plain, batched)
