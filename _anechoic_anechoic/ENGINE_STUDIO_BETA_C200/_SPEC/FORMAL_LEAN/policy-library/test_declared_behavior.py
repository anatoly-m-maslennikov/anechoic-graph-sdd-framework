"""Controls for source extraction, diff matching, and the actual Lean verdict."""
import json
import os
import unittest
from pathlib import Path

from declared_behavior import check_with_lean, compare, scan, verdict_status


class DeclaredBehaviorTest(unittest.TestCase):
    def test_full_scope_requires_declarations_for_inherited_effects(self):
        inherited = {"inherited": True, "verdict": "undeclared"}
        self.assertEqual(verdict_status([inherited], require_declared=False, has_baseline=True), 0)
        self.assertEqual(verdict_status([inherited], require_declared=True, has_baseline=True), 1)
        for verdict in ("unbound", "unresolved_operands"):
            with self.subTest(verdict=verdict):
                self.assertEqual(
                    verdict_status([{"inherited": True, "verdict": verdict}],
                                   require_declared=True, has_baseline=True), 2,
                )
        self.assertEqual(verdict_status([], require_declared=True, has_baseline=False), 2)
        self.assertEqual(
            verdict_status([{"inherited": False, "verdict": "allowed"}],
                           require_declared=True, has_baseline=False), 0,
        )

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

    def test_source_regions_stop_at_child_bindings(self):
        source = """from shutil import copyfile

def basic():
    def helper():
        copyfile("db", "export")

def parent():
    copyfile("db", "parent")
    def child():
        copyfile("db", "child")
        def helper():
            copyfile("db", "child-helper")
    def childlike():
        copyfile("db", "still-parent")
"""
        sites = scan("kernel.py", source)
        authority = {
            ("kernel.py", "basic"): {
                "revision": "basic@1", "permissions": [], "include_nested": True,
            },
            ("kernel.py", "parent"): {
                "revision": "parent@1", "permissions": [], "include_nested": True,
            },
            ("kernel.py", "parent.child"): {
                "revision": "child@1", "permissions": None,
            },
        }
        results = compare(sites, [], ["unbound"] * len(sites), authority)
        self.assertEqual(
            [row["binding_scope"] for row in results],
            ["basic", "parent", "parent.child", None, "parent"],
        )
        authority[("kernel.py", "parent.child")]["include_nested"] = True
        results = compare(sites, [], ["unbound"] * len(sites), authority)
        self.assertEqual(results[3]["binding_scope"], "parent.child")

    @unittest.skipUnless(os.environ.get("LEAN"), "set LEAN to the Lean executable")
    def test_lean_rejects_extra_db_copy_with_same_source(self):
        source = """from shutil import copyfile as copy
from subprocess import run

def publish(other):
    copy("project.db", "approved-export.db")
    copy("project.db", "unasked-for-copy.db")
    copy("project.db", other)
    run(["helper"], timeout=5)

    def helper():
        copy("project.db", "approved-export.db")

    def child():
        copy("project.db", "approved-export.db")

def unbound():
    copy("project.db", "approved-export.db")
"""
        sites = scan("kernel.py", source)
        source_path = json.dumps("project.db")
        destination = json.dumps("approved-export.db")
        permission = {"api": "shutil.copyfile", "operation": "copy_file",
                      "operands": [source_path, destination]}
        authority = {
            ("kernel.py", "publish"): {
                "revision": "fixture@1", "permissions": [permission], "include_nested": True,
            },
            ("kernel.py", "publish.child"): {"revision": "child@1", "permissions": None},
        }
        self.assertEqual(check_with_lean(Path(os.environ["LEAN"]).resolve(), sites, authority),
                         ["allowed", "undeclared", "unresolved_operands", "undeclared",
                          "undeclared", "allowed", "unbound", "unbound"])


if __name__ == "__main__":
    unittest.main()
