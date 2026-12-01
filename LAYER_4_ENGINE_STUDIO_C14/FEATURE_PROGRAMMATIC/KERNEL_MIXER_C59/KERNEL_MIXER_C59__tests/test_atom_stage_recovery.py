"""Check visibility and recovery of a failed Atom scope publication."""

from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
import os

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_projection import (
    NativeQueryProjection,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.query_store import QueryStore


class AtomStageRecoveryTests(TestCase):
    def test_failed_replacement_restores_sources_projection_and_graph(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        control = root / "_anechoic_test"
        control.mkdir()
        manifest = control / "AN-S-1-PROJECT_MANIFEST--manifest.md"
        manifest.write_text(
            "---\natom_family: SPEC\natom_id: AN-S-1\n"
            "container: {component: C00}\ntier: -1\n"
            "context: {template: project_manifest, lens: SPEC}\n"
            "state: {status: active, version: 1, updated_at: '2026-11-19T00:00:00Z'}\n"
            "---\n\n## Summary\n\nExample\n\n"
            "## Claim\n\n### Formal Claim\n\n```python\n"
            "from anechoic.formal_claims import declare_entity\n"
            "from anechoic.model import ProjectManifest\n"
            "declare_entity(entity_name='Project Manifest', "
            "instance=ProjectManifest(name='Example', prefix='AN'))\n```\n"
        )
        selection = SimpleNamespace(
            root=root,
            control_root=control,
            structure_snapshot=None,
            manifest_path=manifest,
            project_prefix="AN",
            manifest_ref="AN-S-1@1",
            project_name="Example",
            manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
        )
        capture = capture_native(selection)
        store = QueryStore(
            extension_directory=Path(
                os.environ.get(
                    "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
                    str(Path.cwd() / ".anechoic_tmp/workbench/extensions"),
                )
            ),
            native=True,
        )
        self.addCleanup(store.close)
        owner = NativeQueryProjection()
        owner.selection = selection
        owner._capture = None
        owner._realization_options = None
        owner._inputs = SimpleNamespace(
            model_generation=None,
            relation_types={"CONTAINED_BY", "CONTAINS"},
            inverses={"CONTAINED_BY": "CONTAINS"},
        )
        owner._publish_realization_metadata = lambda *_: None
        owner._capture = owner._project(store, capture=capture)
        with closing(store._connection.cursor()) as reader:
            reader.execute("BEGIN TRANSACTION READ ONLY")
            before = self._generation(reader)
            owner._inputs.relation_types.add("RELATED")
            new_atom = control / "AN-S-2--other.md"
            new_atom.write_text(
                "---\nidentity: {atom_id: AN-S-2}\n"
                "context: {container: {component: C00}}\n"
                "state: {status: active, version: 1}\n---\n\n## Summary\n\nNew\n"
            )
            candidate = capture_native(selection)
            self.assertEqual(2, len(candidate.atoms))
            original_stage = owner._stage_atom_capture

            def fail_after_stage(*args, **kwargs):
                original_stage(*args, **kwargs)
                self.assertEqual(before, self._generation(reader))
                self.assertEqual([(1, 1, 1)], self._row_counts(reader))
                self.assertEqual(
                    [(2, 2, 2)], self._row_counts(store._connection)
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
            self.assertEqual([(2, 2, 2)], self._row_counts(reader))
            self.assertNotEqual(before, self._generation(reader))
            self.assertEqual(
                [],
                reader.execute(
                    "SELECT * FROM ops.runtime_diagnostics"
                ).fetchall(),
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
