"""Keep the private builder identity through the public recovery entry."""

import json
import unittest
from unittest.mock import patch

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__shared import (
    run_local_release,
)
from ..LAYER_2_LOCAL_RELEASE_C63__tests__shared import SimpleReleaseFixture


class PrivateBuilderRecoveryTests(SimpleReleaseFixture, unittest.TestCase):
    def test_private_round_trip_and_missing_or_changed_identity(self):
        runner, _ = self._runner()
        binding = {"name": "task", "container_id": "a" * 64}
        options = {"run_id": "engine-private", "runner": runner}
        journal = self.root / (
            ".anechoic_runtime/simple_local_release/runs/engine-private/"
            "state.json"
        )
        with patch.dict("os.environ", {"DOCKER_CONTEXT": "orbstack"}):
            result = run_local_release(
                self.root, private_builder=binding, **options
            )
            self.assertEqual("completed", result["outcome"], result)
            self.image.prune_build_cache.assert_called_once_with()
            data = json.loads(journal.read_text())
            self.assertEqual(4, data["schema"])
            self.assertEqual(binding, data["options"][2])
            self.assertTrue(
                any(
                    call.kwargs.get("private_builder") == binding
                    for call in self.image_factory.call_args_list
                )
            )
            for choice in (None, {**binding, "container_id": "b" * 64}):
                result = run_local_release(
                    self.root, resume=True, private_builder=choice, **options
                )
                self.assertEqual("failed", result["outcome"])
                self.assertEqual(
                    "local-release-resume-builder-changed", result["error"]
                )
            resumed = run_local_release(
                self.root, resume=True, private_builder=binding, **options
            )
            self.assertEqual("completed", resumed["outcome"], resumed)
            data = json.loads(journal.read_text())
            data["options"].pop()
            journal.write_text(json.dumps(data))
            invalid = run_local_release(
                self.root, resume=True, private_builder=binding, **options
            )
            self.assertEqual("failed", invalid["outcome"])
            self.assertEqual(
                "local-release-resume-journal-invalid", invalid["error"]
            )
