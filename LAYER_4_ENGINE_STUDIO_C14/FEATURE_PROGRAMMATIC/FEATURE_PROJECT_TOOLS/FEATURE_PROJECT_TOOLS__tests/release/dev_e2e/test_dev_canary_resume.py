"""Exercise Dev E2E continuation and independent failure collection."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.release_image__shared import (
    run_dev_canary,
)

canary = sys.modules[run_dev_canary.__module__]


class DevCanaryResumeTests(IsolatedAsyncioTestCase):
    async def test_scenarios_collect_failures_and_continue_only_unresolved(
        self,
    ):
        outcomes = []
        failures = iter((True, False))

        async def action(name, fail):
            outcomes.append(name)
            if fail:
                raise ValueError("example refusal")

        async def scenarios(run, *_):
            await run("first", action, "first", next(failures))
            await run("second", action, "second", False)

        async def no_lifecycle(*_):
            pass

        first = {"case_revision": "a" * 40}
        again = {"case_revision": "b" * 40}
        with (
            patch.object(canary, "exercise_queries", scenarios),
            patch.object(canary, "exercise_lifecycle", no_lifecycle),
        ):
            for prior, report, failed in (
                ({}, first, True),
                (first, again, False),
            ):
                probe = canary._Probe(Mock(), Path("."), set(), [])
                self.assertEqual(
                    failed,
                    await canary._run_scenarios(
                        probe, {}, "run", (), prior, report
                    ),
                )
        self.assertEqual(["first", "second", "first"], outcomes)
        self.assertEqual("failed", first["mcp_cases"]["first"]["status"])
        self.assertEqual("passed", again["mcp_cases"]["first"]["status"])
        self.assertEqual("a" * 40, again["mcp_cases"]["second"]["revision"])
        self.assertEqual("b" * 40, again["mcp_cases"]["first"]["revision"])

    def test_changed_project_scope_discards_resume_evidence(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        binding = {
            "revision": "a" * 40,
            "environment": "b" * 64,
            "target": {"target": "one"},
        }
        first = {"run_id": "run", "status": "failed"}
        with patch.dict(
            canary.dev_canary_progress.__globals__,
            _suite_identity=lambda _: "same-suite",
        ):
            canary.dev_canary_progress(
                root, root, "run", json.dumps(binding), first
            )
            reports = root / ".anechoic_tmp/test_reports"
            reports.mkdir(parents=True)
            (reports / "test-dev-canary-1.json").write_text(json.dumps(first))
            resolve = canary.dev_canary_progress
            self.assertEqual(
                first, resolve(root, root, "run", json.dumps(binding), {})
            )
            changed_environment = {**binding, "environment": "c" * 64}
            self.assertEqual(
                {},
                resolve(
                    root, root, "run", json.dumps(changed_environment), {}
                ),
            )
            binding["target"]["target"] = "two"
            self.assertEqual(
                {}, resolve(root, root, "run", json.dumps(binding), {})
            )

    def test_engine_dependency_changes_drop_case_reuse(self):
        progress = canary.dev_canary_progress.__globals__
        root = Path(self.enterContext(TemporaryDirectory()))
        harness = root / "release_image/dev_e2e"
        frontend = root / progress["FRONTEND"]
        engine = root / progress["_ENGINE_ENV"]
        harness.mkdir(parents=True)
        frontend.mkdir(parents=True)
        engine.mkdir(parents=True)
        self._write_suite_files(harness, frontend, engine)
        context = json.dumps(
            {"revision": "a" * 40, "environment": "b" * 64, "target": {}}
        )
        for name in ("pyproject.toml", "uv.lock"):
            prior = {"status": "failed"}
            with (
                patch.dict(
                    progress, __file__=str(harness / "_dev_canary_progress.py")
                ),
                patch.dict(progress, _latest_attempt=lambda *_: prior),
            ):
                dev_canary_progress = canary.dev_canary_progress
                dev_canary_progress(root, root, "one", context, prior)
                self.assertEqual(
                    prior, dev_canary_progress(root, root, "one", context, {})
                )
                (engine / name).write_text("modified lock input")
                self.assertEqual(
                    {}, dev_canary_progress(root, root, "one", context, {})
                )

    def _write_suite_files(self, harness, frontend, engine):
        for directory, names in (
            (harness, ("_dev_canary_progress.py", "dev_e2e__shared.py")),
            (
                harness.parent,
                (
                    "dev_canary.py",
                    "_release_canary.py",
                    "_release_canary_support.py",
                    "_release_canary_mcp.py",
                    "_canary_copy.py",
                ),
            ),
            (frontend, ("package.json", "package-lock.json")),
            (engine, ("pyproject.toml", "uv.lock")),
        ):
            for name in names:
                (directory / name).write_text("baseline")
