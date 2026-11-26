import unittest

from ..jobs import _LifecycleJob
from ..lifecycle_queries import requires_project_capture


class ModelCaptureTriggerTests(unittest.TestCase):
    def test_relocated_model_and_draft_activation(self):
        job = _LifecycleJob(deadline=None, name="atom_lifecycle_change_status", arguments={"target": {"ref_id": "AN-S-1"}})
        carrier = {"id": "AN-S-1", "status": "active", "source_path":
                   "control/ONTOLOGY_SCORE_C91/CONTINUANT_PITCHFORK_C9/_DES/a.md"}
        context = {"carriers": [carrier]}
        self.assertTrue(requires_project_capture(job, context, "control"))
        carrier.update(status="draft", source_path="control/ONTOLOGY_SCORE_C91/CONTINUANT_PITCHFORK_C9/_SPEC/01_draft/a.md")
        self.assertFalse(requires_project_capture(job, context, "control"))
        job.arguments["targetStatus"] = "active"
        self.assertTrue(requires_project_capture(job, context, "control"))
        carrier["source_path"] = "elsewhere/CONTINUANT_PITCHFORK_C9/a.md"
        self.assertFalse(requires_project_capture(job, context, "control"))

    def test_archive_uses_index_for_plain_des_and_keeps_model_claims_cold(self):
        target = {"ref_id": "AN-S-1798", "version": 33}
        jobs = (
            _LifecycleJob(deadline=None, name="atom_lifecycle_archive", arguments={"target": target}),
            _LifecycleJob(deadline=None, name="atom_lifecycle_change_status",
                          arguments={"target": target, "targetStatus": "archived"}),
        )
        owner = "control/ONTOLOGY_SCORE_C82/CONTINUANT_PITCHFORK_C9"
        carrier = {"id": "AN-S-1798", "status": "active"}
        context = {"carriers": [carrier]}
        for path, full_capture in (
            (f"{owner}/_DES/AN-S-1798-DES--prose.md", False),
            (f"{owner}/_DES/AN-S-1798-DES-MANIFEST_PROPERTY--property.md", True),
            (f"{owner}/_SPEC/AN-S-1798-SPEC-MANIFEST_NODE--node.md", True),
        ):
            carrier["source_path"] = path
            for job in jobs:
                with self.subTest(path=path, tool=job.name):
                    self.assertEqual(full_capture, requires_project_capture(job, context, "control"))
