"""Fixtures for replacement promotion tests."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import capture_native  # fmt: skip

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared \
    import (
    InputError,
    promote_draft,
)
# fmt: on
from ._replacement_promotion_sources import SOURCE_0, SOURCE_1, SOURCE_2


class ReplacementFixture:
    def prepare_replacement(self):
        root = self.control / "UNIT_C9"
        self.paths = [
            root / "_SPEC/AN-S-3196-SPEC--declare-applicable-principle.md",
            root / "_SPEC/AN-S-3302-SPEC--set-the-applicable-principle-"
            "encapsulation.md",
            root / "01_draft/AN-S-3196@3-draft-SPEC-MANIFEST_NODE--declare-"
            "applicable-principle.md",
        ]
        for path, text in zip(
            self.paths, (SOURCE_0, SOURCE_1, SOURCE_2), strict=False
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.params = {
            "target": {"ref_id": "AN-S-3196@3-draft", "version": 3},
            "targetStatus": "ready",
        }

    def promote(self):
        return promote_draft(
            self.selection,
            self.params,
            current_rows=capture_native(self.selection).atoms,
        )

    def archive_predecessor(self):
        archived = (
            self.control
            / "UNIT_C9/09_archived/AN-S-3302@1-SPEC--set-the-applicable-"
            "principle-encapsulation.md"
        )
        archived.parent.mkdir(parents=True)
        archived.write_text(
            self.paths[1]
            .read_text()
            .replace("status: active", "status: archived")
        )
        self.paths[1].unlink()
        return archived


class TicketReplacementFixture:
    def add_replacement(self, draft):
        import yaml

        _, text, body = draft.read_text().split("---", 2)
        header = yaml.safe_load(text)
        header["relations"] = {"IS_REPLACEMENT_FOR": ["AN-T-1"]}
        draft.write_text(
            "---\n" + yaml.safe_dump(header, sort_keys=False) + "---" + body
        )

    def prepare_ticket_tree(self):
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ATOM_LIFECYCLE \
            .ATOM_LIFECYCLE__shared import create_draft  # fmt: skip

        parent = create_draft(
            self.selection, self.new, current_rows=self.rows
        )["savedDraft"]
        child = create_draft(
            self.selection,
            {
                "newAtom": {
                    "template": "task",
                    "container": {"atom": parent["atom_id"]},
                    "body": "\n## Summary\n\nChild\n",
                }
            },
            current_rows=capture_native(self.selection).atoms,
        )["savedDraft"]
        child_path = self.root / child["path"]
        self.add_replacement(child_path)
        params = {
            "target": {"ref_id": parent["ref_id"], "version": 1},
            "targetStatus": "backlog",
        }
        return child_path, params

    def assert_backlog_refused(self, child_path, params):
        original = self.path.read_text()
        backlog = self.path.parent / "backlog" / self.path.name
        backlog.parent.mkdir()
        backlog.write_text(
            original.replace("status: active", "status: backlog")
        )
        self.path.unlink()
        with self.assertRaisesRegex(InputError, "Current Ready or Active"):
            promote_draft(
                self.selection,
                params,
                current_rows=capture_native(self.selection).atoms,
            )
        self.assertTrue(backlog.exists())
        self.assertTrue(child_path.exists())
        backlog.unlink()
        self.path.write_text(original)
