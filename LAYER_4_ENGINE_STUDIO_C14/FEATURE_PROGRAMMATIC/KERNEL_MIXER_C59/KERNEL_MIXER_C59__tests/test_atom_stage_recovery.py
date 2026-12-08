"""Check visibility and recovery of a failed Atom scope publication."""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest import TestCase
import os

from pydantic import BaseModel

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_project,
    projection_capture_request,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_projection import (
    NativeQueryProjection,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.query_store import QueryStore


class _Selection(BaseModel):
    root: Path
    control_root: Path
    control_relative: Path
    structure_snapshot: Path | None = None
    manifest_path: Path
    project_prefix: str
    manifest_ref: str
    project_name: str
    manifest_sha256: str


class _ModelInputs(BaseModel):
    model_generation: tuple[str, str, str] | None = None
    relation_types: set[str]
    inverses: dict[str, str]


class AtomStageRecoveryTests(TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        control = root / "_anechoic_test"
        control.mkdir()
        manifest = control / "AN-S-1-PROJECT_MANIFEST--manifest.md"
        manifest.write_text(
            "---\natom_family: SPEC\natom_id: AN-S-1\n"
            "container: {component: C00}\ntier: -1\n"
            "context: {template: project_manifest, viewpoint: SPEC}\n"
            "state: {status: active, version: 1, updated_at: '2026-11-19T00:00:00Z'}\n"
            "---\n\n## Summary\n\nExample\n\n"
            "## Claim\n\n### Formal Claim\n\n```python\n"
            "from anechoic.formal_claims import declare_entity\n"
            "from anechoic.model import ProjectManifest\n"
            "declare_entity(entity_name='Project Manifest', "
            "instance=ProjectManifest(name='Example', prefix='AN'))\n```\n"
        )
        selection = _Selection(
            root=root,
            control_root=control,
            control_relative=control.relative_to(root),
            structure_snapshot=None,
            manifest_path=manifest,
            project_prefix="AN",
            manifest_ref="AN-S-1@1",
            project_name="Example",
            manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
        )
        self.selection = selection
        self.store = self._open_store()
        self.addCleanup(lambda: self.store.close())
        owner = NativeQueryProjection()
        owner.selection = selection
        owner._capture = None
        owner._realization_options = None
        owner._inputs = _ModelInputs(
            model_generation=None,
            relation_types={"CONTAINED_BY", "CONTAINS"},
            inverses={"CONTAINED_BY": "CONTAINS"},
        )
        owner._publish_realization_metadata = lambda *_: None
        owner._archive_pending = ()
        self.owner = owner

    def _open_store(self):
        return QueryStore(
            extension_directory=Path(
                os.environ.get(
                    "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
                    str(Path.cwd() / ".anechoic_tmp/workbench/extensions"),
                )
            ),
            database_path=self.selection.root / "query.duckdb",
            native=True,
        )

    def test_failed_replacement_restores_sources_projection_and_graph(self):
        selection, owner, store = self.selection, self.owner, self.store
        capture = capture_native(selection)
        owner._capture = owner._project(store, capture=capture)
        with closing(store._connection.cursor()) as reader:
            reader.execute("BEGIN TRANSACTION READ ONLY")
            before = self._generation(reader)
            owner._inputs.relation_types.add("RELATED")
            new_atom = selection.control_root / "AN-S-2--other.md"
            new_atom.write_text(
                "---\nidentity: {atom_id: AN-S-2}\n"
                "context: {container: {component: C00}}\n"
                "state: {status: active, version: 1}\n---\n\n## Summary\n\nNew\n"
            )
            for suffix in ("one", "two"):
                self._write_atom(
                    selection.control_root / f"AN-S-3--{suffix}.md",
                    suffix,
                    atom_id="AN-S-3",
                )
            candidate = capture_native(selection)
            self.assertEqual(2, len(candidate.atoms))
            original_stage = owner._stage_atom_capture

            def fail_after_stage(*args, **kwargs):
                original_stage(*args, **kwargs)
                self.assertEqual(before, self._generation(reader))
                self.assertEqual([(1, 1, 1)], self._row_counts(reader))
                self.assertEqual(
                    [(2, 4, 4)], self._row_counts(store._connection)
                )
                raise ValueError("admission failed after staging")

            owner._stage_atom_capture = fail_after_stage
            with self.assertRaisesRegex(ValueError, "admission failed"):
                owner._project(store, capture=candidate)
            reader.execute("COMMIT")
            self.assertEqual(before, self._generation(reader))
            self.assertEqual([(1, 1, 1)], self._row_counts(reader))
            self.assertEqual(
                [("AN-S-1",)],
                store._connection.execute(
                    "SELECT ref FROM GRAPH_TABLE(anechoic MATCH (v:Reference) "
                    "COLUMNS (v.ref)) WHERE ref = 'AN-S-1'"
                ).fetchall(),
            )
            self.assertTrue(store._available)
            self.assertEqual(
                [("ValueError",)],
                reader.execute(
                    "SELECT code FROM ops.runtime_diagnostics"
                ).fetchall(),
            )
            owner._stage_atom_capture = original_stage
            owner._project(store, capture=candidate)
            self.assertEqual([(2, 4, 4)], self._row_counts(reader))
            self.assertNotEqual(before, self._generation(reader))
            self.assertEqual(
                [],
                reader.execute(
                    "SELECT * FROM ops.runtime_diagnostics"
                ).fetchall(),
            )

    def test_rejected_duplicates_are_staged_through_edits_and_offline_removal(
        self,
    ):
        selection, owner, store = self.selection, self.owner, self.store
        control = selection.control_root
        first = control / "AN-S-2--first.md"
        second = control / "later/AN-S-2--second.md"
        second.parent.mkdir()
        self._write_atom(first, "First")
        initial = capture_project(selection)
        owner._capture = owner._project(store, capture=initial)
        receipts = "SELECT scope, generation, coverage FROM ops.source_generations ORDER BY scope"
        before_scopes = store._connection.execute(receipts).fetchall()
        self._write_atom(second, "Second")
        scope = {PurePosixPath(second.parent.relative_to(selection.root))}
        self.assertEqual(
            "capture_delta",
            projection_capture_request(
                selection, previous=initial, paths=scope
            )["operation"],
        )
        merged = capture_project(selection, previous=initial, paths=scope)
        full = capture_project(selection)
        self.assertEqual(full.rejected_duplicates, merged.rejected_duplicates)
        self.assertEqual(full.ingestion_issues, merged.ingestion_issues)
        owner._capture = owner._publish_atom_capture(
            store, merged, selection, incremental=True, coverage=scope
        )
        after_scopes = store._connection.execute(receipts).fetchall()
        self.assertEqual(before_scopes[1], after_scopes[1])
        self.assertNotEqual(before_scopes[2][1], after_scopes[2][1])
        self.assertEqual([str(next(iter(scope)))], after_scopes[2][2])
        incremental_rows = self._staged_duplicates()
        self.assertEqual(
            ["First", "Second"],
            [
                body.decode().strip().splitlines()[-1]
                for _, body, _ in incremental_rows
            ],
        )
        self.assertEqual(
            {False}, {admitted for _, _, admitted in incremental_rows}
        )
        self.assertEqual([("AN-S-1",)], self._public_atoms())
        self.assertEqual([(1, 3, 3)], self._row_counts(store._connection))
        self.assertEqual(
            [("JSON", "BLOB", "JSON", "BOOLEAN")],
            store._connection.execute(
                "SELECT DISTINCT typeof(parsed), typeof(body), "
                "typeof(containment), typeof(admitted) FROM stg.atoms"
            ).fetchall(),
        )
        self.assertEqual(
            [(3,)],
            store._connection.execute(
                "SELECT parsed_count FROM ops.source_generations WHERE scope='atoms'"
            ).fetchall(),
        )
        self.assertEqual(
            [("duplicate_current", 2), ("duplicate_revision", 2)],
            store._connection.execute(
                "SELECT code, count(*) FROM ops.ingestion_issues_atoms "
                "GROUP BY code ORDER BY code"
            ).fetchall(),
        )
        owner._capture = owner._project(store, capture=full)
        self.assertEqual(incremental_rows, self._staged_duplicates())

        self._write_atom(second, "Replacement")
        self.assertEqual(
            "capture",
            projection_capture_request(selection, previous=full, paths=scope)[
                "operation"
            ],
        )
        replacement = capture_project(selection, previous=full, paths=scope)
        owner._capture = owner._project(store, capture=replacement)
        self.assertIn(b"Replacement", self._staged_duplicates()[1][1])

        store.close()
        second.unlink()
        second.parent.rmdir()
        offline = capture_project(selection)
        self.store = self._open_store()
        owner._capture = None
        owner._project(self.store, capture=offline, use_retained=True)
        self.assertEqual([("AN-S-1",), ("AN-S-2",)], self._public_atoms())
        self.assertEqual([(2, 2, 2)], self._row_counts(self.store._connection))
        self.assertEqual(
            [
                (
                    first.relative_to(selection.root).as_posix(),
                    b"\n## Summary\n\nFirst\n",
                    True,
                )
            ],
            self._staged_duplicates(),
        )
        self.assertEqual(
            [],
            self.store._connection.execute(
                "SELECT code FROM ops.ingestion_issues_atoms"
            ).fetchall(),
        )

    def test_unreadable_atoms_keep_admitted_and_attempted_issues(self):
        selection, owner, store = self.selection, self.owner, self.store
        admitted = selection.control_root / "AN-S-2--invalid.md"
        pending = selection.control_root / "AN-S-3--invalid.md"
        admitted.write_text("---\nidentity: [\n---\n")
        owner._capture = owner._project(
            store, capture=capture_native(selection)
        )
        pending.write_text(admitted.read_text())
        found = capture_native(selection)
        owner._record_atom_failure(
            store, found, ValueError("candidate aborted")
        )
        query = (
            "SELECT relative_path, code, attempted FROM ops.ingestion_issues_atoms "
            "ORDER BY relative_path, code"
        )
        previous = store._connection.execute(query).fetchall()
        self.assertEqual([False, True], [row[2] for row in previous])
        issues = [
            issue | {"code": "read_error", "message": "read denied"}
            for issue in found.ingestion_issues
        ]
        unreadable = replace(found, ingestion_issues=issues)
        owner._capture = owner._project(store, capture=unreadable)
        current = store._connection.execute(query).fetchall()
        self.assertEqual(
            sorted(
                [
                    *previous,
                    *((path, "read_error", False) for path, _, _ in previous),
                ]
            ),
            current,
        )
        admitted.unlink()
        pending.unlink()
        owner._project(store, capture=capture_native(selection))
        self.assertEqual([], store._connection.execute(query).fetchall())

    def _public_atoms(self):
        return self.store._connection.execute(
            "SELECT reference FROM atoms ORDER BY reference"
        ).fetchall()

    def _staged_duplicates(self):
        return self.store._connection.execute(
            "SELECT relative_path, body, admitted FROM stg.atoms "
            "WHERE exact_ref = 'AN-S-2@1' ORDER BY relative_path"
        ).fetchall()

    @staticmethod
    def _write_atom(path, summary, *, atom_id="AN-S-2"):
        path.write_text(
            f"---\nidentity: {{atom_id: {atom_id}}}\n"
            "context: {container: {component: C00}}\n"
            "state: {status: active, version: 1}\n---\n\n"
            f"## Summary\n\n{summary}\n"
        )

    @staticmethod
    def _generation(reader):
        return reader.execute(
            "SELECT generation FROM ops.source_generations WHERE scope = 'atoms'"
        ).fetchone()

    @staticmethod
    def _row_counts(connection):
        return connection.execute(
            "SELECT (SELECT count(*) FROM atoms), "
            "(SELECT count(*) FROM stg.atoms), (SELECT count(*) FROM src.atom_carriers)"
        ).fetchall()
