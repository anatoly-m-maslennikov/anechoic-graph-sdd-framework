"""Check lifecycle publication before the completion receipt."""

from threading import RLock
from unittest import TestCase
from unittest.mock import Mock

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.lifecycle_publication import (
    complete_lifecycle,
)


class LifecycleForwardPublicationTest(TestCase):
    def setUp(self):
        self.client = Mock(_interface_lock=RLock(), typed_publication=False)
        self.client.write_request.side_effect = lambda _op, receipt: receipt

    def test_known_effects_are_published_before_receipt(self):
        outcome = {
            "effects": [
                {"operation": "modify", "state": "known", "target": "a.md"}
            ]
        }
        result = complete_lifecycle(self.client, outcome)
        self.client._publish_watched_atoms.assert_called_once_with(
            [{"operation": "update", "old_path": None, "new_path": "a.md"}],
            full=False,
        )
        self.assertEqual("published", result["publication"])

    def test_unknown_effect_uses_full_capture_and_failures_are_reported(self):
        self.client._publish_watched_atoms.side_effect = RuntimeError(
            "unavailable"
        )
        result = complete_lifecycle(
            self.client, {"effects": [{"state": "unknown"}]}
        )
        self.client._publish_watched_atoms.assert_called_once_with(
            [], full=True
        )
        self.assertEqual("failed", result["publication"])

    def test_no_effect_and_uncertain_outcome_do_not_capture(self):
        for outcome in ({"effects": []}, None):
            result = complete_lifecycle(self.client, outcome)
            self.assertEqual("not_required", result["publication"])
        self.client._publish_watched_atoms.assert_not_called()
