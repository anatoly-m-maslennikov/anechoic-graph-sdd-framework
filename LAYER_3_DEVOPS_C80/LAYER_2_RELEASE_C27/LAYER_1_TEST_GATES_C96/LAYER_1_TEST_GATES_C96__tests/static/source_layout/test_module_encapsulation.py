"""Check the module gate against resolved Python source files."""

from functools import partial
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from LAYER_1_TEST_GATES_C96 import boundary_lint
from LAYER_1_TEST_GATES_C96.module_encapsulation import (
    module_encapsulation__shared as gate,
)


class ModuleEncapsulationTests(unittest.TestCase):
    def scan(self, files):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        package = root / "LAYER_4_ENGINE_STUDIO_C14" / "fixtures"
        package.mkdir(parents=True)
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
        for name, code in files.items():
            (package / name).write_text(code, encoding="utf-8")
        resolve = partial(
            boundary_lint._request, (boundary_lint._REALIZATION, str(root))
        )
        scanned, findings = gate.scan_project(root, resolve)
        self.assertEqual(scanned, len(files))
        return [
            (path.name, line, kind, detail)
            for path, line, _, kind, detail in findings
        ]

    def test_cross_file_access_resolves_imports_and_reexports(self):
        findings = self.scan(
            {
                "state.py": "_entries = []\n\ndef _refresh():\n    _entries.clear()\n",
                "api.py": "from .state import _entries as entries\n",
                "client.py": """\
from . import state as storage
from . import api
from .api import entries
from .state import _refresh as refresh
alias = entries
alias.append(1)
storage._entries[0] = 2
value = storage._entries
refresh()
api.entries.clear()
api.entries = []
setattr(storage, "_entries", [])

def shadowed(storage):
    storage._entries.clear()
""",
            }
        )
        matches = [(name, line, kind) for name, line, kind, _ in findings]
        self.assertEqual(
            matches,
            [
                ("api.py", 1, "module-private-import"),
                ("client.py", 4, "module-private-import"),
                ("client.py", 6, "module-write"),
                ("client.py", 7, "module-write"),
                ("client.py", 8, "module-private-read"),
                ("client.py", 9, "module-private-call"),
                ("client.py", 10, "module-write"),
                ("client.py", 11, "module-write"),
                ("client.py", 12, "module-write"),
            ],
        )
        self.assertTrue(findings[2][-1].endswith("/state.py)"))
        self.assertTrue(findings[-2][-1].endswith("/api.py)"))

    def test_module_state_reports_escapes_and_retained_mutable_inputs(self):
        findings = self.scan(
            {
                "state.py": """\
_entries = []

def store(values: list[int], value: int):
    global _entries
    alias = values
    _entries = alias
    _entries.append(value)
    _entries.append(values)

def snapshot():
    return list(_entries)

def expose(callback):
    alias = _entries
    callback(alias)
    return alias

def shadowed(_entries):
    return _entries
"""
            }
        )
        self.assertEqual(
            [(line, kind, name) for _, line, kind, name in findings],
            [
                (6, "module-retained-mutable-input", "_entries"),
                (8, "module-retained-mutable-input", "_entries"),
                (15, "module-mutable-reference-escape", "_entries"),
                (16, "module-mutable-reference-escape", "_entries"),
            ],
        )
