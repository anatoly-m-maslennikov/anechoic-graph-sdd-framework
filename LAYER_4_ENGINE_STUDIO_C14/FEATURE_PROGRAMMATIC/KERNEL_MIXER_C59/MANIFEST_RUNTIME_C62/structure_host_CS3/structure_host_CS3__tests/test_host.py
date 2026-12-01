import json
from pathlib import Path
import tempfile
import unittest

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    read_structure,
)


class HostTest(unittest.TestCase):
    def test_invalid_paths_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "active.json"
            path.write_text('{"model_sha256":"x", "model_sha256":"y"}')
            with self.assertRaises(ValueError):
                read_structure(path)
            data = {
                "model_sha256": "x",
                "project": {"ref": "p", "sha256": "h"},
                "components": {
                    "C": {
                        "parent": None,
                        "ref": "r",
                        "sha256": "h",
                        "fields": {"name": "n"},
                        "source_path": "../outside",
                    }
                },
            }
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                read_structure(path)


if __name__ == "__main__":
    unittest.main()
