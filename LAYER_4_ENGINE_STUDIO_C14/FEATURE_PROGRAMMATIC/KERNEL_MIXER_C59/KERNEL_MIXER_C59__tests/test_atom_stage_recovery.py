"""Check staging after an Atom projection failure."""

from contextlib import closing, contextmanager
from pathlib import Path
from threading import RLock
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

import duckdb

from ...FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_types import (
    NativeCapture,
)
from ..kernel_runtime.native_query_projection import NativeQueryProjection


class AtomStageRecoveryTests(TestCase):
    def test_failed_admission_does_not_leak_intermediate_carrier(self):
        with closing(duckdb.connect()) as connection:
            store = SimpleNamespace(_connection=connection, _lock=RLock())
            owner = NativeQueryProjection()
            owner._inputs = SimpleNamespace(
                model_generation=None, relation_types={}, inverses={}
            )
            owner._component_ids = list

            @contextmanager
            def transaction(store):
                store._connection.execute("BEGIN")
                try:
                    yield
                    store._connection.execute("COMMIT")
                except BaseException:
                    store._connection.execute("ROLLBACK")
                    raise

            owner._transaction = transaction
            selection = SimpleNamespace(root=Path("/project"), manifest_sha256="m")
            original = NativeCapture([], [], {"a.md": "old"})
            intermediate = NativeCapture([], [], {"b.md": "bad"})
            retry = NativeCapture([], [], {"c.md": "new"})
            owner._capture = original
            owner._stage_atom_capture(store, original, selection)
            owner._atom_stage_unadmitted = False

            with patch(
                "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime."
                "native_query_projection.project_native_delta",
                side_effect=[ValueError("admission failed"), True],
            ):
                with self.assertRaisesRegex(ValueError, "admission failed"):
                    owner._publish_atom_capture(store, intermediate, selection)
                owner._publish_atom_capture(store, retry, selection)

            self.assertEqual(
                [("c.md",)],
                connection.execute(
                    "SELECT relative_path FROM src.atom_carriers"
                ).fetchall(),
            )
