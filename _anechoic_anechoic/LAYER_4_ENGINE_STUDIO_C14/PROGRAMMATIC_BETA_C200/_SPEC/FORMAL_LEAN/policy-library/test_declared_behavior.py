"""Controls for source extraction, diff matching, and the actual Lean verdict."""
import json
import os
from pathlib import Path
import unittest

from declared_behavior import check_with_lean, compare, scan


class DeclaredBehaviorTest(unittest.TestCase):
    def test_generation_create_and_mode_are_visible(self):
        source = """import os as operating_system

def generation(path, mode):
    operating_system.open(path, operating_system.O_WRONLY | operating_system.O_CREAT)
    operating_system.open(path, mode)
    return open(path, "w")
"""
        rows = scan("kernel.py", source)
        self.assertEqual(
            [row.operation for row in rows],
            ["create_file", "open_file_for_write", "open_file_mode", "create_file",
             "truncate_file", "open_file_for_write"],
        )
        self.assertTrue(all(row.operands[0] is None for row in rows))

    def test_shadowed_copy_is_not_resolved_as_stdlib(self):
        self.assertEqual(
            scan("kernel.py", "from shutil import copy\ndef action(copy):\n    copy('a', 'b')\n"),
            [],
        )

    def test_diff_keeps_one_inherited_copy_and_detects_branch_change(self):
        prior = "from shutil import copy\ndef action(enabled):\n    copy('a', 'b')\n"
        repeated = prior + "    copy('a', 'b')\n"
        results = compare(scan("kernel.py", "\n" + repeated), scan("kernel.py", prior),
                          ["unbound", "unbound"], {})
        self.assertEqual([row["inherited"] for row in results], [True, False])
        conditional = prior.replace("    copy", "    if enabled:\n        copy")
        results = compare(scan("kernel.py", conditional), scan("kernel.py", prior), ["unbound"], {})
        self.assertFalse(results[0]["inherited"])

    @unittest.skipUnless(os.environ.get("LEAN"), "set LEAN to the Lean executable")
    def test_lean_rejects_extra_db_copy_with_same_source(self):
        source = """from shutil import copyfile as copy
from subprocess import run

def publish(other):
    copy("project.db", "approved-export.db")
    copy("project.db", "unasked-for-copy.db")
    copy("project.db", other)
    run(["helper"], timeout=5)

def unbound():
    copy("project.db", "approved-export.db")
"""
        sites = scan("kernel.py", source)
        source_path = json.dumps("project.db")
        destination = json.dumps("approved-export.db")
        permission = {"api": "shutil.copyfile", "operation": "copy_file",
                      "operands": [source_path, destination]}
        authority = {("kernel.py", "publish"): {"revision": "fixture@1", "permissions": [permission]}}
        self.assertEqual(check_with_lean(Path(os.environ["LEAN"]).resolve(), sites, authority),
                         ["allowed", "undeclared", "unresolved_operands", "undeclared",
                          "undeclared", "unbound"])


if __name__ == "__main__":
    unittest.main()
