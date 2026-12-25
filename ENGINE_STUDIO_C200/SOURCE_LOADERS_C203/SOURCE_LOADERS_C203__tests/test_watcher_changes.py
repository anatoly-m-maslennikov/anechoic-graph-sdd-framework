"""Stage final observed paths after a settled carrier move."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase

from .._watcher_changes import retained_path_changes
from ..ANECHOIC_LOADER_C211.load_anechoic._capture import capture_carriers
from ..ANECHOIC_LOADER_C211.load_anechoic._types import Change, StagedAtom
from ..staging_sources import watched_changes

CARRIER = b"""---
atom_family: SPEC
atom_id: AN-S-12
container: {component: C14}
tier: 1
context: {template: decision, viewpoint: SPEC}
state: {status: ready, version: 1}
---

## Summary

Move completed
"""


class RetainedWatcherChanges(TestCase):
    def test_update_then_move_captures_the_destination_once(self):
        with TemporaryDirectory() as scratch:
            root = Path(scratch).resolve()
            control = root / "atoms"
            control.mkdir()
            draft, ready = control / "draft.md", control / "ready.md"
            draft.write_bytes(CARRIER)
            draft.rename(ready)
            batch = (
                {
                    "operation": "update",
                    "old_path": None,
                    "new_path": "atoms/draft.md",
                },
                {
                    "operation": "move",
                    "old_path": "atoms/draft.md",
                    "new_path": "atoms/ready.md",
                },
            )
            watcher = SimpleNamespace(changes=lambda *, timeout: batch)
            events, changes = watched_changes(watcher, root, (control,), 0)
            self.assertEqual(events, batch)
            self.assertEqual(
                changes, (Change("renamed", str(draft), str(ready)),)
            )
            reads = []

            def read(path):
                reads.append(path)
                return Path(path).read_bytes()

            result = capture_carriers(SimpleNamespace(changes=changes), read)
            self.assertEqual(reads, [str(ready)])
            self.assertIsInstance(result.changes[0].carrier, StagedAtom)

    def test_moves_keep_each_unsuperseded_side(self):
        self.assertEqual(
            retained_path_changes(
                [
                    Change("renamed", "/a.md", "/b.md"),
                    Change("renamed", "/b.md", "/c.md"),
                    Change("created", "/a.md"),
                ]
            ),
            (Change("renamed", "/b.md", "/c.md"), Change("created", "/a.md")),
        )
