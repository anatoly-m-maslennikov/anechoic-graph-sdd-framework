"""Model-declared status groups retain latest Atom identity."""

import json
from pathlib import Path
import tempfile
import unittest


# fmt: off
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND \
    .FEATURE_IWE_CONSOLE_BACKEND__shared import (
        SourceReader, compile_schema, compile_status_groups,
        load_image_schema, schema_asset,
    )
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.python.python__shared import (
    parse_structured_python_model_claim,
)
# fmt: on
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
    DeclarationSource,
    RelationRegistry,
    _atom_facts,
    compile_content_schema,
)
from . import test_source_reader as fixtures


class StatusGroupTests(unittest.TestCase):
    def _numbered_current_history(self, fixture):
        current = fixture._write_atom(
            "MAIN",
            "04_requirement",
            "current.md",
            atom_id="CA-R-820",
            status="Active",
        )
        history = fixture._write_atom(
            "MAIN",
            "04_requirement",
            "history.md",
            atom_id="CA-R-821",
            status="Active",
            parts=("099_archived",),
        )
        return current, history

    def _numbered_sources(self, fixture):
        current, history = self._numbered_current_history(fixture)
        fixture._write_atom(
            "MAIN",
            "04_requirement",
            "drafted.md",
            atom_id="CA-R-822",
            status="Active",
            version=2,
            parts=("000_draft",),
        )
        fixture._write_atom(
            "MAIN",
            "04_requirement",
            "projection.md",
            atom_id="CA-R-823",
            status="Active",
            parts=("_projection",),
        )
        fixture._write_atom(
            "MAIN",
            "04_requirement",
            "done.md",
            atom_id="CA-R-824",
            status="Active",
            parts=("020_done",),
        )
        fixture._write_atom(
            "MAIN",
            "04_requirement",
            "legacy.md",
            atom_id="CA-R-825",
            status="Active",
            parts=("archive",),
        )
        return current, history

    def _assert_history_moves(self, fixture, reader, current, history):
        moved = history.parent.parent / history.name
        history.rename(moved)
        rows, _ = reader.capture(
            [
                {
                    "operation": "move",
                    "old_path": history.relative_to(fixture.root).as_posix(),
                    "new_path": moved.relative_to(fixture.root).as_posix(),
                }
            ]
        )
        self.assertIn("CA-R-821", {row["id"] for row in rows})
        target = history.parent / current.name
        current.rename(target)
        rows, _ = reader.capture(
            [
                {
                    "operation": "move",
                    "old_path": current.relative_to(fixture.root).as_posix(),
                    "new_path": target.relative_to(fixture.root).as_posix(),
                }
            ]
        )
        self.assertNotIn("CA-R-820", {row["id"] for row in rows})

    def test_numbered_history_cold_scan_and_incremental_moves(self):
        fixture = fixtures.SourceReaderTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        current, history = self._numbered_sources(fixture)
        reader = SourceReader(fixture.root, include_archived=False)
        rows, _ = reader.capture()
        by_id = {row["id"]: row for row in rows}
        self.assertNotIn("CA-R-821", by_id)
        self.assertEqual("Current", by_id["CA-R-823"]["status_group"])
        self.assertNotIn("CA-R-825", by_id)
        self.assertEqual("Current", by_id["CA-R-824"]["status_group"])
        self.assertEqual(
            ("Draft", "CA-R-822@2-draft"),
            (by_id["CA-R-822"]["status_group"], by_id["CA-R-822"]["ref"]),
        )
        self._assert_history_moves(fixture, reader, current, history)

    def _round_trip_groups(self):
        declarations = parse_structured_python_model_claim(
            "\n"
            "classify(\n"
            '    address="Atom/(.Header.Context.Role := Plan)/('
            ".Header.State.Status := Backlog).Header.State.Stat"
            'us",\n'
            '    axis="Status Group", value="Backlog",\n'
            ")\n"
        )
        source = DeclarationSource("CA-R-1539", 1, "status.md")
        groups = compile_status_groups(
            [(declaration, source) for declaration in declarations]
        )
        self.assertEqual((("Plan", "Backlog", "Backlog"),), groups)
        with tempfile.TemporaryDirectory() as directory:
            asset = Path(directory) / "schema.json"
            asset.write_bytes(
                schema_asset(
                    [],
                    compile_schema(
                        [], compile_content_schema([]), status_groups=groups
                    ),
                )
            )
            self.assertEqual(
                3, json.loads(asset.read_bytes())["schema_version"]
            )
            self.assertEqual(groups, load_image_schema(asset).status_groups)

        return groups

    def _current_plan_sources(self, fixture):
        backlog = fixture._write_atom(
            "MAIN",
            "03_plan",
            "backlog.md",
            atom_id="CA-P-810",
            status="Backlog",
            form="Plan",
        )
        active = fixture._write_atom(
            "MAIN",
            "03_plan",
            "active.md",
            atom_id="CA-P-811",
            status="Active",
            form="Plan",
        )
        return backlog, active

    def _plan_sources(self, fixture):
        backlog, active = self._current_plan_sources(fixture)
        draft = fixture._write_atom(
            "MAIN",
            "03_plan",
            "draft.md",
            atom_id="CA-P-812",
            status="Draft",
            form="Plan",
            version=2,
        )
        path_draft = fixture._write_atom(
            "MAIN",
            "03_plan",
            "path-draft.md",
            atom_id="CA-P-813",
            status="Backlog",
            form="Plan",
            version=2,
            parts=("draft",),
        )
        archived = fixture._write_atom(
            "MAIN",
            "03_plan",
            "archived.md",
            atom_id="CA-P-814",
            status="Archived",
            form="Plan",
        )
        for path in (backlog, active, draft, path_draft, archived):
            path.write_text(
                path.read_text().replace('role: "Requirement"', 'role: "Plan"')
            )
        return backlog

    def _assert_plan_rows(self, rows):
        self.assertEqual(
            ("Backlog", "CA-P-810"),
            (rows["CA-P-810"]["status_group"], rows["CA-P-810"]["ref"]),
        )
        self.assertEqual(
            ("Current", "CA-P-811"),
            (rows["CA-P-811"]["status_group"], rows["CA-P-811"]["ref"]),
        )
        self.assertEqual(
            ("Draft", "CA-P-812@2-draft"),
            (rows["CA-P-812"]["status_group"], rows["CA-P-812"]["ref"]),
        )
        self.assertEqual(
            ("Draft", "CA-P-813@2-draft"),
            (rows["CA-P-813"]["status_group"], rows["CA-P-813"]["ref"]),
        )
        self.assertNotIn("CA-P-814", rows)
        rows["CA-P-810"]["header_json"]["relations"] = {
            "RELATES_TO": ["CA-P-811"]
        }
        registry = RelationRegistry(
            frozenset({"RELATES_TO"}), {}, {}, frozenset()
        )
        self.assertIn(
            ("Atom", "CA-P-810", "RELATES_TO", "Atom", "CA-P-811"),
            list(_atom_facts(rows["CA-P-810"], {}, registry)),
        )

    def test_formal_mapping_round_trips_and_keeps_latest_references(self):
        groups = self._round_trip_groups()

        fixture = fixtures.SourceReaderTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        backlog = self._plan_sources(fixture)
        reader = SourceReader(
            fixture.root, status_groups=groups, include_archived=False
        )
        rows, _ = reader.capture()
        rows = {row["id"]: row for row in rows}
        self._assert_plan_rows(rows)
        backlog.write_text(
            backlog.read_text().replace(
                'status: "Backlog"', 'status: "Active"'
            )
        )
        changed, _ = reader.capture(
            [
                {
                    "operation": "update",
                    "old_path": None,
                    "new_path": backlog.relative_to(fixture.root).as_posix(),
                }
            ]
        )
        row = next(row for row in changed if row["id"] == "CA-P-810")
        self.assertEqual(
            ("Current", "CA-P-810"), (row["status_group"], row["ref"])
        )


if __name__ == "__main__":
    unittest.main()
