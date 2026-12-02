"""Check conservative Dev E2E selection and HTTP API evidence."""

from contextlib import nullcontext
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.dev_e2e.dev_e2e__shared import (
    dev_canary_progress,
)

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.release_image__shared import (
    run_dev_canary,
)

progress = dev_canary_progress.__globals__


class SelectionTests(unittest.TestCase):
    def test_host_build_selects_event_source_feature(self):
        from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.dev_e2e import (
            _dev_canary_host as host,
        )

        engine = Path("/fixture/engine")
        target = Path("/fixture/target")
        environment = {"ANECHOIC_C61_CAPTURE_BIN": "/fixture/graph"}
        with patch.object(host, "_build_loader", return_value=target) as build:
            host._configure_loaders(engine, environment)
        build.assert_called_once_with(
            engine,
            host._ATOM_CRATE,
            environment,
            "--no-default-features",
            "--features",
            "event-source",
        )
        self.assertEqual(
            str(target / "release/anechoic-atom-ingest"),
            environment["ANECHOIC_ATOM_INGEST"],
        )

    def test_python_capture_still_builds_a_separate_rust_watcher(self):
        from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.dev_e2e import (
            _dev_canary_host as host,
        )

        engine = Path("/fixture/engine")
        target = Path("/fixture/target")
        environment = {
            "ANECHOIC_ATOM_INGEST": "python",
            "ANECHOIC_C61_CAPTURE_BIN": "/fixture/graph",
        }
        with patch.object(host, "_build_loader", return_value=target) as build:
            host._configure_loaders(engine, environment)
        build.assert_called_once_with(
            engine,
            host._ATOM_CRATE,
            environment,
            "--no-default-features",
            "--features",
            "event-source",
        )
        self.assertEqual("python", environment["ANECHOIC_ATOM_INGEST"])
        self.assertEqual(
            str(target / "release/anechoic-atom-ingest"),
            environment["ANECHOIC_ATOM_WATCHER"],
        )

    def test_proven_changes_and_unknown_baseline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            git, baseline = self._init_repo(root)
            console = str(progress["FRONTEND"]) + "/src/test.ts"
            mcp = (
                "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/"
                "MCP_PATCHBAY_C21/FEATURE_MCP/server.py"
            )
            for path, expected in (
                ("README.md", (False, False)),
                ("version.toml", (False, False)),
                ("LAYER_5_PROJECT_DOCUMENTATION_C97/guide.md", (False, False)),
                (console, (True, False)),
                (mcp, (False, True)),
                ("shared.py", (True, True)),
            ):
                git("reset", "--hard", "-q", baseline)
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("changed")
                git("add", ".")
                git("commit", "-qm", "change")
                ctx = MagicMock(
                    revision=git("rev-parse", "HEAD"),
                    production_source_sha=baseline,
                )
                result = progress["select_suites"](root, ctx)
                self.assertEqual(
                    expected,
                    tuple(
                        result[k] != "unchanged" for k in ("console", "mcp")
                    ),
                )
                self.assertEqual("always required", result["api"])
            self._assert_unknown(root, ctx)

    def _init_repo(self, root):
        def git(*args):
            return (
                subprocess.check_output(("git", *args), cwd=root)
                .decode()
                .strip()
            )

        git("init", "-q")
        git("config", "user.email", "test@example.org")
        git("config", "user.name", "Test")
        (root / "README.md").write_text("baseline")
        git("add", ".")
        git("commit", "-qm", "baseline")
        return git, git("rev-parse", "HEAD")

    def _assert_unknown(self, root, ctx):
        ctx.production_source_sha = "f" * 40
        result = progress["select_suites"](root, ctx)
        self.assertNotEqual("unchanged", result["console"])
        self.assertNotEqual("unchanged", result["mcp"])
        result = progress["select_suites"](root, None)
        self.assertEqual("baseline unavailable", result["console"])

    def test_api_contract_checks_catalog_and_query(self):
        binding = MagicMock(instance_id="a" * 64)
        admission = MagicMock(return_value=binding)
        admission.close = MagicMock()
        http = MagicMock()
        http.get.return_value.json.return_value = {
            "result": {"tools": [{"name": "query_run"}]}
        }
        http.post.return_value.json.return_value = {
            "project": {"instance_id": binding.instance_id},
            "result": {"value": {"rows": [[42]]}},
        }
        client = MagicMock()
        client.__enter__.return_value = http
        with (
            patch("httpx2.Client", return_value=client),
            patch(
                "FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared.AdmissionClient",
                return_value=admission,
            ),
        ):
            result = progress["check_api"](
                "http://fixture",
                Path("/tmp/project"),
                {"control_root": "/tmp"},
            )
        self.assertEqual(
            "SELECT 42", http.post.call_args.kwargs["json"]["arguments"]["sql"]
        )
        self.assertEqual({"status": "passed", "catalog_tools": 1}, result)

    def test_api_runs_for_each_selection_and_database_is_retained(self):
        module = sys.modules[run_dev_canary.__module__]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for mcp, console in (
                ("unchanged", "unchanged"),
                ("changed", "unchanged"),
                ("unchanged", "changed"),
            ):
                report = {"tools": []}

                def progress_fn(*args):
                    report["suite_selection"] = {
                        "api": "always required",
                        "mcp": mcp,
                        "console": console,
                    }
                    return {}

                async def exercise(*args):
                    return False

                overrides = self._host_overrides(progress_fn, exercise)
                with (
                    patch.multiple(module, **overrides),
                    self._staging_patches() as patches,
                ):
                    result = run_dev_canary(
                        root,
                        root,
                        {"seed_ref": "AN-S-1"},
                        "run",
                        report,
                        context="context",
                    )
                self.assertEqual(0, result)
                overrides["check_api"].assert_called_once()
                overrides["check_shared_projects"].assert_called_once()
                self.assertEqual(
                    {"status": "passed"}, report["shared_projects"]
                )
                patches.retain.assert_called_once()
                self.assertEqual(
                    console != "unchanged", overrides["_check_browser"].called
                )
                self.assertEqual(
                    mcp != "unchanged", overrides["_exercise"].called
                )

    def _host_overrides(self, progress_fn, exercise):
        def host(_source, _project, artifacts):
            mode = "poll" if sys.platform == "darwin" else "native"
            (artifacts / "host-runtime.log").write_text(
                'ANECHOIC_STARTUP_TIMING {"phase":"atom_loader_started","loader":"rust"}\n'
                f'ANECHOIC_STARTUP_TIMING {{"phase":"atom_watcher_ready","loader":"rust","mode":"{mode}","pid":123}}\n'
            )
            return nullcontext("http://host")

        return dict(
            dev_canary_progress=progress_fn,
            check_shared_projects=MagicMock(return_value={"status": "passed"}),
            host_canary=host,
            check_api=MagicMock(return_value={"status": "passed"}),
            _exercise=MagicMock(side_effect=exercise),
            _check_browser=MagicMock(return_value=False),
            seed_editable_drafts=lambda *args: [],
            _copy_release_entrypoint=lambda *args: None,
        )

    def _staging_patches(self):
        from contextlib import ExitStack

        base = "FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image"
        stack = ExitStack()
        stack.enter_context(
            patch(base + "._release_canary._stage_canary_project")
        )
        stack.enter_context(
            patch(
                base + "._release_canary_support._selection",
                side_effect=lambda x: x,
            )
        )
        stack.enter_context(
            patch(base + "._release_canary_support._verify_manifest")
        )
        retain = stack.enter_context(
            patch(base + "._canary_restart.retain_database")
        )
        stack.retain = retain
        return stack
