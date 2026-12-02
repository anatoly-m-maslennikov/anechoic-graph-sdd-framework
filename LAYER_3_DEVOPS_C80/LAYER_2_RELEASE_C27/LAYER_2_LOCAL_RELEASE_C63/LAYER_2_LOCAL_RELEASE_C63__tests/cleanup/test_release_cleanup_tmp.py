"""Exercise the release's 48-hour scratch retention policy."""

import errno
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)
from release_runtime_settings.release_runtime_settings__shared import (
    retention_settings_root,
    runtime_retention,
    runtime_timeout,
)
from LAYER_2_LOCAL_RELEASE_C63.release_cleanup_tmp import (
    prune_release_logs,
    prune_temporary_files,
)
from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__tests.\
    LAYER_2_LOCAL_RELEASE_C63__tests__shared \
    import SimpleReleaseFixture  # fmt: skip


class TemporaryCleanupTests(unittest.TestCase):
    def test_removes_only_entries_strictly_older_than_cutoff(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            temporary = root / ".anechoic_tmp"
            stale = temporary / "run/old.log"
            stale.parent.mkdir(parents=True)
            stale.touch()
            outside = root / "outside"
            outside.mkdir()
            marker = outside / "keep"
            marker.touch()
            link = temporary / "external-link"
            link.symlink_to(outside, target_is_directory=True)
            for path in (stale, stale.parent, marker, link):
                os.utime(path, (10, 10), follow_symlinks=False)
            keep = [
                temporary / name
                for name in (
                    "exactly-48h.log",
                    "fresh.log",
                    "local_release_installation/installation.lock",
                    "atom_lifecycle/write.lock",
                    "cache/uv/cached",
                    "workbench/playwright-browsers/chrome",
                    "workbench/extensions/duckpgq.duckdb_extension",
                    "rmed-base-revise/resumable.json",
                )
            ]
            for path, modified in zip(
                keep, (11, 12, 10, 10, 10, 10, 10, 10), strict=True
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
                os.utime(path, (modified, modified))
            with patch(
                "LAYER_2_LOCAL_RELEASE_C63.release_cleanup_tmp.time.time_ns",
                return_value=(48 * 3600 + 11) * 10**9,
            ):
                self.assertEqual((3, []), prune_temporary_files(root))
            self.assertFalse(stale.parent.exists())
            self.assertFalse(link.is_symlink())
            self.assertTrue(marker.is_file())
            for path in keep:
                self.assertTrue(path.is_file(), path)

    def test_archive_ttl_preserves_open_run(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        archive = root / ".anechoic_runtime/logs/local_release"
        for run in ("expired", "open", "fresh"):
            path = archive / run / "build.log"
            path.parent.mkdir(parents=True)
            path.touch()
            if run != "fresh":
                os.utime(path, (10, 10))
        with patch(
            "LAYER_2_LOCAL_RELEASE_C63.release_cleanup_tmp.open_artifacts",
            return_value=[
                (None, None, (str((archive / "open").relative_to(root)),))
            ],
        ):
            prune_release_logs(root, 30)
        self.assertFalse((archive / "expired/build.log").exists())
        self.assertTrue((archive / "open/build.log").is_file())
        self.assertTrue((archive / "fresh/build.log").is_file())

    def test_retention_uses_exact_mounted_root_or_standalone_project(self):
        mount = Path(self.enterContext(TemporaryDirectory())).resolve()
        project = mount / "nested" / "project"
        project.mkdir(parents=True)
        filename = ".anechoic_global_runtime_settings.toml"
        for root, hours in ((mount, 7), (project.parent, 8), (project, 9)):
            (root / filename).write_text(
                f"[retention]\ntemporary_hours = {hours}\n"
            )
        with patch.dict(os.environ, {"ANECHOIC_MOUNTED_STARTUP": "0"}):
            self.assertEqual(9, runtime_retention(project)["temporary_hours"])
        with patch.dict(
            os.environ,
            {
                "ANECHOIC_MOUNTED_STARTUP": "1",
                "ANECHOIC_PROJECTS_ROOT": str(mount),
            },
        ):
            self.assertEqual(7, runtime_retention(project)["temporary_hours"])

    def test_host_release_discovers_and_pins_the_verified_mount(self):
        mount = Path(self.enterContext(TemporaryDirectory())).resolve()
        nested = mount / "nested"
        project = nested / "project"
        project.mkdir(parents=True)

        def observation(root, container):
            canonical = root / ".anechoic_global_runtime_settings.toml"
            identity = sha256(f"{canonical}\0{root}".encode()).hexdigest()
            return {
                "Id": container,
                "State": {"Running": True},
                "Config": {
                    "Env": [
                        "ANECHOIC_MOUNTED_STARTUP=1",
                        f"ANECHOIC_PROJECTS_ROOT={root}",
                        f"ANECHOIC_SHARED_RUNTIME_ID={identity}",
                    ],
                    "Labels": {
                        "com.docker.compose.service": "shared-mcp",
                        "com.docker.compose.project": f"anechoic-shared-{identity[:16]}",
                    },
                },
                "Mounts": [
                    {
                        "Type": "bind",
                        "Source": str(root),
                        "Destination": str(root),
                        "RW": True,
                    }
                ],
            }

        container = "a" * 64
        row = observation(mount, container)
        target = (
            "release_runtime_settings.release_runtime_settings__shared"
            "._docker_observation"
        )
        with patch.dict(os.environ, {"ANECHOIC_MOUNTED_STARTUP": "0"}):
            with patch(target, side_effect=[container, json.dumps([row])]):
                self.assertEqual(
                    mount, retention_settings_root(project, discover=True)
                )
            with patch(target, return_value="") as docker:
                self.assertEqual(
                    project, retention_settings_root(project, discover=True)
                )
                self.assertEqual(
                    mount,
                    retention_settings_root(
                        project, str(mount), discover=True
                    ),
                )
                docker.assert_called_once()
            other = "b" * 64
            observations = json.dumps([row, observation(nested, other)])
            with patch(
                target, side_effect=[f"{container}\n{other}", observations]
            ):
                with self.assertRaisesRegex(
                    ValueError, "Multiple mounted runtimes"
                ):
                    retention_settings_root(project, discover=True)
            row["Mounts"][0]["Destination"] = "/wrong"
            with patch(target, side_effect=[container, json.dumps([row])]):
                with self.assertRaisesRegex(ValueError, "identity or bind"):
                    retention_settings_root(project, discover=True)

    def test_folder_only_timeouts_ignore_legacy_and_child_settings(self):
        mount = Path(self.enterContext(TemporaryDirectory())).resolve()
        project = mount / "project"
        project.mkdir()
        canonical = ".anechoic_global_runtime_settings.toml"
        legacy = ".anechoic_runtime_config.toml"
        (mount / legacy).write_text("[timeouts]\nrequest_seconds = 81\n")
        (project / canonical).write_text("[timeouts]\nrequest_seconds = 82\n")
        with patch.dict(
            os.environ,
            {
                "ANECHOIC_MOUNTED_STARTUP": "1",
                "ANECHOIC_PROJECTS_ROOT": str(mount),
                "ANECHOIC_HOST_SETTINGS": str(project / canonical),
            },
        ):
            self.assertEqual(
                30, runtime_timeout("request", mounted_folder=project)
            )
        with patch.dict(os.environ, {"ANECHOIC_MOUNTED_STARTUP": "0"}):
            self.assertEqual(
                81, runtime_timeout("request", mounted_folder=mount)
            )

    def test_folder_only_timeouts_take_canonical_overrides(self):
        mount = Path(self.enterContext(TemporaryDirectory())).resolve()
        project = mount / "parent" / "project"
        project.mkdir(parents=True)
        canonical = ".anechoic_global_runtime_settings.toml"
        (mount / canonical).write_text("[timeouts]\nrequest_seconds = 83\n")
        (project / canonical).write_text("[timeouts]\nrequest_seconds = 84\n")
        with patch.dict(
            os.environ,
            {
                "ANECHOIC_MOUNTED_STARTUP": "1",
                "ANECHOIC_PROJECTS_ROOT": str(mount),
                "ANECHOIC_PROJECT_ROOT": str(project),
            },
        ):
            self.assertEqual(83, runtime_timeout("request"))

    def test_archive_transcript_and_metadata_expire_together(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        run = root / ".anechoic_runtime/logs/local_release/complete"
        run.mkdir(parents=True)
        log, metadata = run / "container.log", run / "container.log.json"
        log.touch()
        metadata.touch()
        os.utime(log, (10, 10))
        self.assertEqual((0, []), prune_release_logs(root, 30))
        self.assertTrue(log.is_file())
        os.utime(metadata, (10, 10))
        prune_release_logs(root, 30)
        self.assertFalse(log.exists())
        self.assertFalse(metadata.exists())

    def test_permission_error_keeps_other_entries_eligible(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            temporary = root / ".anechoic_tmp"
            temporary.mkdir()
            for name in ("blocked.log", "expired.log"):
                path = temporary / name
                path.touch()
                os.utime(path, (10, 10))
            unlink = os.unlink

            def deny_one(name, *, dir_fd):
                if name == "blocked.log":
                    raise PermissionError(errno.EACCES, "Permission denied")
                unlink(name, dir_fd=dir_fd)

            with patch(
                "LAYER_2_LOCAL_RELEASE_C63.release_cleanup_tmp.os.unlink",
                side_effect=deny_one,
            ):
                self.assertEqual(
                    (1, ["blocked.log: Permission denied"]),
                    prune_temporary_files(root),
                )
            self.assertTrue((temporary / "blocked.log").is_file())
            self.assertFalse((temporary / "expired.log").exists())


class FinalTemporaryCleanupTests(SimpleReleaseFixture, unittest.TestCase):
    def test_start_prunes_old_release_scratch_before_gates(self):
        scratch = self.root / ".anechoic_tmp"
        stale = [
            scratch / "simple_local_release/old-stage/generated",
            scratch / "release/staging/old-stage/generated",
        ]
        retained = scratch / "release/staging/open-stage/generated"
        other = scratch / "workbench/atom-loader/partial"
        for path in (*stale, retained, other):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
            os.utime(path, (10, 10))
        runner, calls = self._runner()

        def checked_runner(argv, cwd):
            if "--phase" in argv:
                for path in stale:
                    self.assertFalse(path.exists())
                self.assertTrue(retained.is_file())
                self.assertTrue(other.is_file())
            return runner(argv, cwd)

        with patch(
            "LAYER_2_LOCAL_RELEASE_C63.release_cleanup_tmp.open_artifacts",
            return_value=[
                (str(retained.parent.relative_to(self.root)), None, ())
            ],
        ):
            result = run_local_release(
                self.root, run_id="prune-before-gates", runner=checked_runner
            )
        self.assertEqual("completed", result["outcome"], result)
        self.assertTrue(any("--phase" in argv for argv in calls))

    def test_final_release_expires_scratch_and_records_result(self):
        stale = self.root / ".anechoic_tmp/old-run.log"
        stale.parent.mkdir(exist_ok=True)
        stale.touch()
        os.utime(stale, (10, 10))
        runner, _ = self._runner()
        result = run_local_release(
            self.root, run_id="tmp-expiry", runner=runner
        )
        self.assertEqual("completed", result["outcome"], result)
        self.assertFalse(stale.exists())
        self.assertIn(
            "Removed 1 temporary paths older than 48 hours and 0 archived log paths older than 30 days.",
            (self.root / result["receipt_path"]).read_text(),
        )
