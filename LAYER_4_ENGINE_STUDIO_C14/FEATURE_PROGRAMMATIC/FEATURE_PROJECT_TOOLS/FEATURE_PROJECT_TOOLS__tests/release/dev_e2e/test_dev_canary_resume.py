"""Exercise Dev E2E continuation and independent failure collection."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.release_image__shared import (
    run_dev_canary,
)

canary = sys.modules[run_dev_canary.__module__]


class DevCanaryResumeTests(IsolatedAsyncioTestCase):
    def _restart_module(self):
        from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image import (
            _release_canary,
        )

        return sys.modules[_release_canary.copy_database.__module__]

    def test_restart_requires_the_passed_runs_exact_database(self):
        restart = self._restart_module()
        source = Path(self.enterContext(TemporaryDirectory())).resolve()
        artifacts = source / ".anechoic_tmp/test_reports/dev-e2e-case"
        project = artifacts / "restart-project"
        database = project / restart.PROJECT_DATABASE
        database.parent.mkdir(parents=True)
        database.write_bytes(b"retained")
        report = artifacts / "report.json"
        report.write_text(
            json.dumps(
                {
                    "phase": "dev-canary",
                    "status": "passed",
                    "run_id": "run",
                    "case_scope": {"project": str(source)},
                    "artifacts": str(artifacts),
                    "restart_seed": "AN-S-42",
                    "restart_database_sha256": sha256(b"retained").hexdigest(),
                }
            )
        )
        self.assertEqual(
            (project, "AN-S-42"),
            restart.restart_checkpoint(source, report, source, "run", "AN"),
        )
        target = source / "copy"
        restart.copy_database(project, target)
        (target / restart.PROJECT_DATABASE).write_bytes(b"container changes")
        self.assertEqual(b"retained", database.read_bytes())
        database.write_bytes(b"changed")
        with self.assertRaisesRegex(restart.CanaryError, "unverified"):
            restart.restart_checkpoint(source, report, source, "run", "AN")

    def test_restart_evidence_refuses_cold_start(self):
        restart = self._restart_module()
        rust_marker = (
            'ANECHOIC_STARTUP_TIMING {"phase":"atom_loader_started","loader":"rust"}\n'
            'ANECHOIC_STARTUP_TIMING {"phase":"atom_watcher_ready","loader":"rust","mode":"poll","pid":123}'
        )
        for operation in ("reuse", "replace"):
            line = f"Workbench INFO database_edit operation={operation} table=projection row_count=4"
            with (
                self.subTest(operation=operation),
                patch.object(restart.subprocess, "run") as logs,
            ):
                logs.return_value.stdout = rust_marker
                logs.return_value.stderr = line
                if operation == "reuse":
                    restart.require_startup_evidence(
                        Path("."), "container", reused_database=True
                    )
                else:
                    with self.assertRaisesRegex(
                        restart.CanaryError, "did-not-reuse"
                    ):
                        restart.require_startup_evidence(
                            Path("."), "container", reused_database=True
                        )

    def test_startup_evidence_rejects_the_python_loader_in_the_image(self):
        restart = self._restart_module()
        with patch.object(restart.subprocess, "run") as logs:
            logs.return_value.stdout = 'ANECHOIC_STARTUP_TIMING {"phase":"atom_loader_started","loader":"python"}'
            logs.return_value.stderr = ""
            with self.assertRaisesRegex(
                restart.CanaryError, "observe the rust"
            ):
                restart.require_startup_evidence(
                    Path("."), "container", reused_database=False
                )

    def test_watcher_evidence_requires_reconciled_rust_poll_process(self):
        restart = self._restart_module()
        prefix = "ANECHOIC_STARTUP_TIMING "
        marker = {
            "phase": "atom_watcher_ready",
            "loader": "rust",
            "mode": "poll",
            "pid": 123,
        }
        restart.require_watcher([prefix + json.dumps(marker)], "poll")
        for change in (
            {"loader": "python"},
            {"mode": "native"},
            {"pid": 0},
            {"phase": "atom_loader_started"},
        ):
            with (
                self.subTest(change=change),
                self.assertRaises(restart.CanaryError),
            ):
                restart.require_watcher(
                    [prefix + json.dumps(marker | change)], "poll"
                )
        read = Mock(side_effect=[[], [prefix + json.dumps(marker)]])
        with patch.object(restart.time, "sleep"):
            restart.wait_for_watcher(read, "poll")
        self.assertEqual(read.call_count, 2)

    def test_packaged_startup_rejects_missing_watcher_evidence(self):
        restart = self._restart_module()
        with (
            patch.object(restart.subprocess, "run") as logs,
            patch.object(restart, "image_timeout", return_value=0),
        ):
            logs.return_value.stdout = 'ANECHOIC_STARTUP_TIMING {"phase":"atom_loader_started","loader":"rust"}'
            logs.return_value.stderr = ""
            with self.assertRaisesRegex(
                restart.CanaryError, "poll Rust Atom watcher"
            ):
                restart.require_startup_evidence(
                    Path("."), "container", reused_database=False
                )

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

    async def test_mcp_only_exercises_database_rebuild(self):
        session = Mock()
        session.call_tool = AsyncMock(
            return_value=Mock(
                structured_content={"status": "ready", "target": "all"},
                is_error=False,
            )
        )
        probe = canary._Probe(session, Path("/tmp"), {"query_rebuild"}, [])
        report = {"suite_selection": {"console": "unchanged"}}

        async def empty(*args):
            pass

        with (
            patch.object(canary, "exercise_queries", empty),
            patch.object(canary, "exercise_lifecycle", empty),
        ):
            failed = await canary._run_scenarios(
                probe, {}, "run", (), {}, report
            )
        self.assertFalse(failed)
        session.call_tool.assert_awaited_once_with(
            "query_rebuild", {"project_root": "/tmp", "target": "all"}
        )
        self.assertEqual(
            "passed", report["mcp_cases"]["query-rebuild"]["status"]
        )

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
            with_null = {**binding, "production_source_sha": None}
            self.assertEqual(
                first, resolve(root, root, "run", json.dumps(with_null), {})
            )
            changed_baseline = {**binding, "production_source_sha": "c" * 40}
            self.assertEqual(
                {},
                resolve(root, root, "run", json.dumps(changed_baseline), {}),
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
                    "_dev_canary_probe.py",
                    "_release_canary.py",
                    "_release_canary_support.py",
                    "_release_canary_mcp.py",
                    "_canary_copy.py",
                    "_canary_restart.py",
                ),
            ),
            (frontend, ("package.json", "package-lock.json")),
            (engine, ("pyproject.toml", "uv.lock")),
        ):
            for name in names:
                (directory / name).write_text("baseline")
