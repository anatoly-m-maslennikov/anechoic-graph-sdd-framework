"""Keep resumed release effects on the original Docker context."""

import json
from subprocess import CompletedProcess
import unittest
from unittest.mock import call, patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)
from ..LAYER_2_LOCAL_RELEASE_C63__tests__shared import SimpleReleaseFixture


class ResumeDockerContextTests(SimpleReleaseFixture, unittest.TestCase):
    def test_continue_uses_recorded_settings_root_in_a_fresh_shell(self):
        runner, _ = self._runner()
        mount = self.root.parent
        options = {"run_id": "mounted-context", "runner": runner}
        should_fail = True

        def fail_first_gate(argv, cwd):
            if should_fail and "--phase" in argv:
                return CompletedProcess(argv, 1, "", "fixture failure")
            return runner(argv, cwd)

        options["runner"] = fail_first_gate
        with patch.dict(
            "os.environ",
            {
                "ANECHOIC_MOUNTED_STARTUP": "1",
                "ANECHOIC_PROJECTS_ROOT": str(mount),
            },
        ):
            failed = run_local_release(self.root, **options)
        self.assertEqual("failed", failed["outcome"], failed)
        should_fail = False
        with (
            patch.dict("os.environ", {"ANECHOIC_MOUNTED_STARTUP": "0"}),
            patch(
                "LAYER_2_LOCAL_RELEASE_C63.release_execution."
                "local_release_runner_delivery.runtime_retention",
                return_value={"temporary_hours": 48, "release_logs_days": 30},
            ) as retention,
        ):
            completed = run_local_release(self.root, resume=True, **options)
        self.assertEqual("completed", completed["outcome"], completed)
        expected_lookup = call(self.root, recorded_root=str(mount))
        self.assertEqual(
            [expected_lookup, expected_lookup], retention.call_args_list
        )

    def test_context_binding_and_legacy_journal(self):
        runner, _ = self._runner()
        options = {"run_id": "engine-context", "runner": runner}
        journal = self.root / (
            ".anechoic_runtime/simple_local_release/runs/engine-context/st"
            "ate.json"
        )
        with patch.dict("os.environ", {"DOCKER_CONTEXT": "orbstack"}):
            completed = run_local_release(self.root, **options)
            self.assertEqual("completed", completed["outcome"], completed)
            self.assertEqual(
                "orbstack", json.loads(journal.read_text())["docker_context"]
            )
        with patch.dict("os.environ", {"DOCKER_CONTEXT": "desktop-linux"}):
            blocked = run_local_release(self.root, resume=True, **options)
            self.assertEqual(
                "local-release-resume-docker-context-changed", blocked["error"]
            )
            data = json.loads(journal.read_text())
            del data["docker_context"]
            journal.write_text(json.dumps(data))
            legacy = run_local_release(self.root, resume=True, **options)
            self.assertEqual("completed", legacy["outcome"], legacy)


if __name__ == "__main__":
    unittest.main()
