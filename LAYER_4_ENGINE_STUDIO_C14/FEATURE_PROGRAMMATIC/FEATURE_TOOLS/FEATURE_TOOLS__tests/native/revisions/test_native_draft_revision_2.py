from pathlib import Path
import sys
import unittest


sys.path.insert(
    0,
    str(
        (ENGINE := (TOOLS := Path(__file__).resolve().parents[3]).parents[1])
        / "IWE_CONSOLE_C43"
    ),
)
sys.path.insert(0, str(TOOLS))

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.native_source_rows__pub import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.ATOM_LIFECYCLE_C35.drafts.native_draft__shared import (
    create_draft,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.ATOM_LIFECYCLE_C35.drafts.promotion.native_draft_promotion_dispatch import (
    promote_draft,
)


import FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests.native.drafts.test_native_lifecycle_draft as fixtures


class NativeRevisionCarrierTests(
    fixtures.NativeRevisionCarrierTests, unittest.TestCase
):
    def test_spec_retry_after_cleanup_failure(self):
        from unittest.mock import patch
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.ATOM_LIFECYCLE_C35.\
            ATOM_LIFECYCLE__shared \
            import effects_module as effects  # fmt: skip

        self.spec("UNIT_C9/__DES/AN-S-4-DES--example.md", "AN-S-4")
        output = create_draft(
            self.selection,
            {"sourceCurrent": {"ref_id": "AN-S-4", "version": 1}},
            current_rows=capture_native(self.selection).atoms,
        )
        ref = output["savedDraft"]["ref_id"]
        params = {
            "target": {"ref_id": ref, "version": 2},
            "targetStatus": "ready",
        }
        original_remove = effects.remove

        def remove(root, path, digest):
            return (
                effects.Result(errors=[{"code": "injected"}])
                if path.parent.name == "01_draft"
                else original_remove(root, path, digest)
            )

        with patch(
            (
                'FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.ATOM_LIFECYCLE_C35.drafts.promotion.native_draft_promotion__shared.effects.remove'
            ),
            side_effect=remove,
        ):
            result = promote_draft(
                self.selection,
                params,
                current_rows=capture_native(self.selection).atoms,
            )
        self.assertEqual("failed", result["outcome"])
        result = promote_draft(
            self.selection,
            params,
            current_rows=capture_native(self.selection).atoms,
        )
        self.assertEqual("completed", result["outcome"])
        self.assertEqual(
            ["remove"], [effect["operation"] for effect in result["effects"]]
        )
