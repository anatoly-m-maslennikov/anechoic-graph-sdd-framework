"""Keep the authored declarations and both findings on the same snapshot."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import NonCallableMock, patch

from ...stg_boundaries import prepare_boundaries


_BOUNDARIES = prepare_boundaries.__module__


class BoundaryPreparationTests(TestCase):
    def test_analysis_receives_same_ownership_as_access_check(self):
        snapshot = NonCallableMock(
            spec_set=["components", "packages"], components={}, packages={}
        )
        sources, ownership, expected = (
            {"a.py": object()},
            object(),
            [("finding",)],
        )
        with (
            patch(
                f"{_BOUNDARIES}.code_access_occurrences",
                return_value=(set(), []),
            ),
            patch(
                f"{_BOUNDARIES}.build_code_access_ownership",
                return_value=ownership,
            ) as build,
            patch(
                f"{_BOUNDARIES}.check_realization_access", return_value=[]
            ) as check,
            patch(
                f"{_BOUNDARIES}.analyze_state", return_value=expected
            ) as analyze,
        ):
            result = prepare_boundaries(
                "root", "control", snapshot, sources, [], None, {}
            )
        self.assertEqual(([], [], expected), result)
        build.assert_called_once()
        check.assert_called_once_with(ownership, sources, [])
        analyze.assert_called_once_with("root", sources, ownership=ownership)

    def test_analysis_runs_without_structure(self):
        sources = {"a.py": object()}
        with patch(f"{_BOUNDARIES}.analyze_state", return_value=[]) as analyze:
            declarations, findings, state = prepare_boundaries(
                "root", "control", None, sources, [], None, {}
            )
        self.assertEqual(([], []), (declarations, state))
        self.assertEqual(
            [
                (
                    "module:a.py",
                    "a.py",
                    None,
                    None,
                    "Package entry",
                    "denied",
                    "Expected one __shared or __public entry in ., found 0",
                )
            ],
            findings,
        )
        analyze.assert_called_once_with("root", sources, ownership=None)

    def test_calls_use_captured_targets_and_named_manifest_boundaries(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        caller, provider = "caller_C1/run.py", "provider_C2/api.py"
        (root / caller).parent.mkdir()
        (root / provider).parent.mkdir()
        (root / caller).write_text(
            "from provider_C2.api import query as read, helper\n"
            "def run():\n    read()\n    helper()\n"
        )
        (root / provider).write_text(
            "def query():\n    return 42\ndef helper():\n    return 7\n"
        )
        denied = self._call_lint(root, [])
        self.assertEqual([0, [], 1], json.loads(denied.stdout)["result"])
        self.assertIn(f"{caller}:3:5: C1 lacks a client", denied.stderr)
        self.assertIn("1 without a unique in-process interface", denied.stderr)
        client = {"component": "C2", "interface": "query"}
        allowed = self._call_lint(root, [client])
        self.assertEqual([0, [], 0], json.loads(allowed.stdout)["result"])
        self.assertIn("1 allowed, 0 denied", allowed.stderr)

    def test_runtime_cli_uses_same_rank_policy_and_reports_dynamic_sites(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        caller, provider = "caller_C1/run.py", "provider_C2/api.py"
        (root / caller).parent.mkdir()
        (root / provider).parent.mkdir()
        (root / caller).write_text(
            "import subprocess\n"
            "def run(callback):\n"
            "    subprocess.run(['python', '-m', 'provider_C2.api'])\n"
            "    callback()\n"
        )
        (root / provider).write_text("pass\n")
        client = {"component": "C2", "interface": "inspect"}
        structure = {
            "C1": self._component(
                "caller",
                {"client": [client]},
                layer=2,
                peer_access="peer-closed",
            ),
            "C2": self._component(
                "provider",
                {
                    "server": {
                        "inspect": {
                            "transport": "cli",
                            "module": "provider_C2.api",
                        }
                    }
                },
                layer=2,
            ),
        }
        denied = self._call_lint(root, [], components=structure)
        self.assertEqual([0, [], 1], json.loads(denied.stdout)["result"])
        self.assertIn(
            f"{caller}:3:5: sibling Runtime call rank", denied.stderr
        )
        self.assertIn("1 unresolved (1 in_process)", denied.stderr)
        structure["C2"]["fields"]["boundaries"]["process"]["layer"] = 1
        allowed = self._call_lint(root, [], components=structure)
        self.assertEqual([0, [], 0], json.loads(allowed.stdout)["result"])
        self.assertIn("1 allowed, 0 denied", allowed.stderr)

    def _call_lint(self, root, clients, *, components=None):
        structure = {
            "model_sha256": "model",
            "project": {"ref": "project", "sha256": "source"},
            "components": components
            or {
                "C1": self._component("caller", {"client": clients}),
                "C2": self._component(
                    "provider",
                    {
                        "server": {
                            "query": {
                                "transport": "in_process",
                                "entry": "api.query",
                            }
                        }
                    },
                ),
            },
        }
        request = {
            "operation": "lint",
            "control_root": str(root),
            "structure": json.dumps(structure),
            "config": {"python_roots": ["."]},
            "import_component": None,
            "check_state": False,
            "require_state": False,
            "check_calls": True,
        }
        module = _BOUNDARIES.rsplit(".", 1)[0] + ".stg_projection__pub"
        return subprocess.run(
            [sys.executable, "-B", "-m", module, str(root)],
            input=json.dumps(request) + "\n",
            text=True,
            capture_output=True,
            check=True,
        )

    @staticmethod
    def _component(name, io, **process):
        boundaries = {"io": io}
        if process:
            boundaries["process"] = {"runtime": True, **process}
        return {
            "parent": "C00",
            "ref": name,
            "sha256": "source",
            "source_path": name + ".md",
            "fields": {"name": name, "boundaries": boundaries},
        }
