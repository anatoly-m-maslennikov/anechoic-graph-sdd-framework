from contextlib import closing
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import NonCallableMock

import duckdb
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture__shared import (
    NativeCapture,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    REALIZATION_PROJECTION_MODULE,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.component_metrics import (
    measure_components,
    refresh_spec_sizes,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_projection import (
    replace_component_metrics,
)


class ComponentMetricsTest(unittest.TestCase):
    def _metric_inputs(self):
        package_paths = {
            "p": "parent_C1",
            "t": "parent_C1/parent_C1__tests",
            "cp": "parent_C1/child_C2",
            "ct": "parent_C1/child_C2/child_C2__tests",
        }
        nodes = [
            (key, "package", "python", path, None, None)
            for key, path in package_paths.items()
        ]
        source_names = [
            "parent_C1/code.py",
            "parent_C1/child_C2/code.py",
            "parent_C1/tests/old.py",
            "parent_C1/test_old.py",
            "parent_C1/parent_C1__tests/test_a.py",
            "parent_C1/parent_C1__tests/assets/fixture.py",
            "parent_C1/child_C2/child_C2__tests/test_child.py",
        ]
        return nodes, source_names

    def _assert_direct_metrics(self, selection, capture):
        nodes, source_names = self._metric_inputs()
        with closing(
            JsonLineClient(
                REALIZATION_PROJECTION_MODULE,
                str(selection.root),
                name="Realization Graph",
            )
        ) as client:
            rows = {
                row[0]: row[1:]
                for row in measure_components(
                    selection,
                    capture,
                    source_names,
                    nodes,
                    [("t", "p"), ("ct", "cp")],
                    client=client,
                )
            }
        self.assertEqual(rows["C1"], (20, 5, 2, 5, 2, 5, 1, 11, 3))
        self.assertEqual(rows["C2"], (0, 0, 0, 3, 1, 6, 1, 0, 0))
        self.assertEqual(rows["C00"], (0,) * 9)

    def _capture_fixture(self):
        return NativeCapture(
            atoms=[
                {
                    "id": "CA-S-1",
                    "ref": "CA-S-1",
                    "status_group": "Current",
                    "_source_bytes": 20,
                    "_content_bytes": "é\r\nx".encode(),
                },
                {
                    "id": "CA-S-2",
                    "ref": "CA-S-2",
                    "status_group": "Draft",
                    "_source_bytes": 100,
                    "_content_bytes": b"draft",
                },
            ],
            containment=[
                {
                    "source_ref": "CA-S-1",
                    "target_kind": "Component",
                    "target_ref": "C1",
                }
            ],
            errors={},
        )

    def test_direct_metrics_and_legacy_exclusions(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            self._write_metric_sources(root)
            structure = root / "structure.json"
            structure.write_text(
                json.dumps(
                    {
                        "model_sha256": "fixture",
                        "project": {"ref": "CA-S-0@1", "sha256": "fixture"},
                        "components": {
                            "C1": {
                                "parent": "C00",
                                "ref": "CA-S-1@1",
                                "sha256": "fixture",
                                "source_path": "manifest.md",
                                "fields": {"name": "Parent"},
                            },
                            "C2": {
                                "parent": "C1",
                                "ref": "CA-S-2@1",
                                "sha256": "fixture",
                                "source_path": "parent_C1/manifest.md",
                                "fields": {"name": "Child"},
                            },
                        },
                    }
                )
            )
            selection = NonCallableMock(
                spec_set=[
                    "root",
                    "control_root",
                    "structure_snapshot",
                    "project_prefix",
                ],
                root=root,
                control_root=root,
                structure_snapshot=structure,
                project_prefix="CA",
            )
            capture = self._capture_fixture()
            self._assert_direct_metrics(selection, capture)

    def _write_metric_sources(self, root):
        def put(name, data):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

        put("parent_C1/code.py", b"x\r\ny\n")
        put("parent_C1/child_C2/code.py", "é\n".encode())
        put("parent_C1/tests/old.py", b"legacy")
        put("parent_C1/test_old.py", b"legacy")
        put("parent_C1/parent_C1__tests/test_a.py", b"test\n")
        put("parent_C1/parent_C1__tests/assets/fixture.py", b"\xff\x00")
        put("parent_C1/parent_C1__tests/assets/text.txt", b"a\r\nb")
        put(
            "parent_C1/parent_C1__tests/assets/project/"
            ".anechoic_anechoic/fixture.md",
            b"atom\n",
        )
        put("parent_C1/child_C2/child_C2__tests/test_child.py", b"child\n")
        put("parent_C1/parent_C1__tests/notes.md", b"ordinary documentation")

    def test_no_structure(self):
        self.assertEqual(
            measure_components(
                NonCallableMock(
                    spec_set=["structure_snapshot"], structure_snapshot=None
                ),
                None,
                {},
                [],
                [],
                client=None,
            ),
            [],
        )

    def test_spec_refresh_keeps_realization_measurements(self):
        capture = NativeCapture(
            atoms=[
                {
                    "id": "CA-S-1",
                    "ref": "CA-S-1",
                    "status_group": "Current",
                    "_source_bytes": 25,
                    "_content_bytes": b"first\nsecond\n",
                }
            ],
            containment=[
                {
                    "source_ref": "CA-S-1",
                    "target_kind": "Component",
                    "target_ref": "C1",
                }
            ],
            errors={},
        )
        with duckdb.connect() as connection:
            replace_component_metrics(
                connection, [("C1", 20, 6, 1, 5, 2, 5, 1, 11, 3)]
            )
            self.assertEqual(
                [("C1", 25, 13, 2, 5, 2, 5, 1, 11, 3)],
                refresh_spec_sizes(connection, capture, "CA"),
            )


if __name__ == "__main__":
    unittest.main()
