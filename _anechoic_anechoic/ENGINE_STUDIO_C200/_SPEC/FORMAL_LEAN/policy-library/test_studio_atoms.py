from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
from unittest.mock import patch

from studio_atoms import atoms, by_id


class StudioAtomScope(unittest.TestCase):
    def setUp(self):
        storage = TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        self.root = Path(storage.name)
        self.active = self.write("_SWE/AN-S-1-SWE-DECISION--active.md", "active")
        self.draft = self.write("01_draft/AN-S-2@1-draft-SWE-DECISION--draft.md", "draft")
        self.write("09_archived/AN-S-3@1-SWE-DECISION--archive.md", "archived")
        self.write("_SWE/AN-S-4-SWE-DECISION--misfiled.md", "draft")

    def write(self, relative, status):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\nstate:\n  status: {status}\n---\n\n## Summary\n\nTest\n")
        return path

    def test_default_uses_declared_active_status(self):
        with patch.dict(os.environ, {"ANECHOIC_STUDIO_INCLUDE_DRAFTS": "0"}):
            self.assertEqual(atoms(self.root), [self.active])
            self.assertEqual(by_id(self.root, ["AN-S-1"]), [self.active])
            with self.assertRaisesRegex(ValueError, "AN-S-2: expected one selected Studio Spec"):
                by_id(self.root, ["AN-S-2"])

    def test_authoring_review_has_explicit_draft_access(self):
        with patch.dict(os.environ, {"ANECHOIC_STUDIO_INCLUDE_DRAFTS": "1"}):
            self.assertEqual(by_id(self.root, ["AN-S-1", "AN-S-2"]), [self.active, self.draft])

    def test_resolution_rejects_ambiguous_active_identity(self):
        self.write("other/_SWE/AN-S-1-SWE-DECISION--duplicate.md", "active")
        with self.assertRaisesRegex(ValueError, "AN-S-1: expected one selected Studio Spec, found 2"):
            by_id(self.root, ["AN-S-1"])
