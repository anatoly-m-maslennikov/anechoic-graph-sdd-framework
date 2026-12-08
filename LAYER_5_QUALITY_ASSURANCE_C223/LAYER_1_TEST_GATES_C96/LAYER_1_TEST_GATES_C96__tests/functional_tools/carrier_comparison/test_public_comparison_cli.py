"""Exercise the published comparison CLI with a mixed witness."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)


_ASSETS = Path(__file__).parent / "assets/c88_public_chain.json"
_CLI = "FEATURE_PROGRAMMATIC.ARCHITECTURE_ANALYSIS_C73.IMPLEMENTATION_VERIFICATION_C74.carrier_compare"
_TRANSLATOR_ENV = ("AUTOFORM_CHECKOUT", "JOERN_HOME", "LEAN_PATH")


class PublicComparisonCLITests(unittest.TestCase):
    @unittest.skipUnless(
        all(os.environ.get(name) for name in _TRANSLATOR_ENV),
        "Autoform and its Lean libraries are not configured",
    )
    def test_pinned_mixed_witness_and_rejections(self):
        root = Path(__file__).resolve().parents[5]
        studio = root / "LAYER_4_ENGINE_STUDIO_C14"
        request = json.loads(_ASSETS.read_text())["request"]
        lean = os.environ.get("ANECHOIC_TEST_LEAN", "lean")
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            path = folder / "request.json"
            path.write_text(json.dumps(request), encoding="utf-8")
            code, report = self._run_comparison(root, studio, path, lean)
            self.assertEqual(
                (0, "no_mismatch_in_cases"), (code, report["status"]), report
            )
            self._assert_mixed_report(request, report["public_report"])
            staged = folder / "stale"
            for pin in (request["manifest"], request["solution"]):
                source = root / pin["path"]
                target = staged / pin["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
            relative = next(iter(request["implementation_sha256"]))
            source = (
                studio
                / "FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75"
                / "LAYER_2_FORMAL_SPECIFICATION_C94"
                / relative
            )
            target = staged / source.relative_to(root)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes() + b"\n# changed\n")
            code, stale = self._run_comparison(staged, studio, path, lean)
            self.assertEqual((1, "unresolved"), (code, stale["status"]), stale)
            self.assertIsNone(stale["public_report"])
            self.assertIn("source digest changed", json.dumps(stale))

    def _run_comparison(self, target, studio, path, lean):
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                _CLI,
                "--root",
                str(target),
                "--component",
                "C88",
                "--pins",
                str(path),
                "--lean",
                lean,
            ],
            cwd=studio,
            capture_output=True,
            text=True,
            timeout=runtime_timeout("build"),
            check=False,
        )
        return result.returncode, json.loads(result.stdout)

    def _assert_mixed_report(self, request, observed):
        self.assertEqual("conflicting", observed["status"])
        sources = {
            "manifest": request["manifest"],
            "solution": request["solution"],
            "contract": request["manifest"],
        }
        self.assertEqual(sources, observed["sources"])
        directions = observed["directions"]
        self.assertEqual(
            ["manifest_contract", "manifest_solution", "contract_solution"],
            list(directions),
        )
        self.assertEqual(
            ["unresolved", "conflicting", "conflicting"],
            [row["status"] for row in directions.values()],
        )
        match = ("a", 2, 2, "matched")
        missing = ("m", 8, None, "unresolved")
        conflict = ("z", 1, 3, "conflicting")
        self.assertEqual(
            [
                [match, missing, ("z", 1, 1, "matched")],
                [match, missing, conflict],
                [match, conflict],
            ],
            [
                [
                    (fact["key"], fact["left"], fact["right"], fact["status"])
                    for fact in direction["facts"]
                ]
                for direction in directions.values()
            ],
        )

    def test_worker_classification_proof_rejects_swapped_branches(self):
        lean = os.environ.get("ANECHOIC_TEST_LEAN") or shutil.which("lean")
        if not lean:
            self.skipTest("Lean unavailable")
        worker = json.loads(_ASSETS.read_text())["worker"]
        digest = (
            "ecd51442045a764fe51a9bceb74f248d4b86c48b5d6d800cc8fe909e5a3276b6"
        )
        self.assertEqual(digest, hashlib.sha256(worker.encode()).hexdigest())
        branch = 'then "matched" else "conflicting"'
        self.assertEqual(1, worker.count(branch))
        proof = """
theorem matching (key value : String) (right : List (String × String))
    (found : String × String)
    (h : right.find? (fun item => item.1 == key) = some found)
    (eqv : sameValue found.2 value = true) :
    compare [(key,value)] right = ["matched"] := by
  unfold _root_.compare
  simp [h, eqv]
theorem conflicting (key value : String) (right : List (String × String))
    (found : String × String)
    (h : right.find? (fun item => item.1 == key) = some found)
    (neq : sameValue found.2 value = false) :
    compare [(key,value)] right = ["conflicting"] := by
  unfold _root_.compare
  simp [h, neq]
"""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "Worker.lean"
            mutant = worker.replace(
                branch, 'then "conflicting" else "matched"'
            )
            for source, expected in ((worker, True), (mutant, False)):
                path.write_text(source + proof, encoding="utf-8")
                result = subprocess.run(
                    [lean, "-DwarningAsError=true", str(path)],
                    capture_output=True,
                    text=True,
                    timeout=runtime_timeout("work"),
                    check=False,
                )
                output = result.stdout + result.stderr
                self.assertEqual(expected, result.returncode == 0, output)
                if not expected:
                    self.assertEqual(2, output.count("unsolved goals"), output)
