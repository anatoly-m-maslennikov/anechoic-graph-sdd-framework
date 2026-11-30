"""Verify the import ownership linter through its CLI."""

from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[7]
MODULE = "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.import_ownership"


def _lint(files):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for relative, code in files.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(code, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", "-m", MODULE, str(root)],
            cwd=ROOT / "LAYER_4_ENGINE_STUDIO_C14",
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )


class ImportOwnershipTest(unittest.TestCase):
    def test_descendant_shared_imports_are_reported_without_failing(self):
        parent_import = "from parent.parent__shared import NAME, OTHER\n"
        result = _lint(
            {
                "parent/parent__shared.py": "NAME = 'example'\nOTHER = 2\n",
                "parent/same_package.py": parent_import,
                "parent/child/child__shared.py": parent_import,
                "parent/child/grandchild/grandchild__shared.py": parent_import,
                "parent/child/child__tests/test_example.py": parent_import,
                "parent_peer/parent_peer__shared.py": parent_import,
            }
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(
            "Child-to-ancestor __shared imports (report only): 3\n"
            "  Depth 1: 1\n"
            "  Depth 2: 2\n",
            result.stdout,
        )

    def test_named_python_forwarding_resolves_to_original_owner(self):
        result = _lint(
            {
                "owner/process.py": "class Original: pass\n",
                "owner/owner__shared.py": "from .process import Original\n",
                "bridge/private.py": (
                    "from owner.owner__shared import Original as Forwarded\n"
                ),
                "bridge/bridge__shared.py": (
                    "from .private import Forwarded as Alias\n"
                ),
                "caller/bad.py": "from bridge.bridge__shared import Alias\n",
                "caller/good.py": "from owner.owner__shared import Original\n",
                "caller/caller__shared.py": "pass\n",
            }
        )
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("caller/bad.py:1:1: Alias passes through", result.stderr)
        self.assertIn(
            "Import Original from the defining Package's entry (owner)",
            result.stderr,
        )
        self.assertNotIn("caller/good.py:", result.stderr)

    def test_a_wrapper_or_rebound_name_belongs_to_its_own_package(self):
        result = _lint(
            {
                "owner/owner__shared.py": "class Original: pass\n",
                "bridge/bridge__shared.py": (
                    "from owner.owner__shared import Original as Alias\ndef "
                    "Alias():\n    return 1\ndef wrap():\n    return Alia"
                    "s()\n"
                ),
                "caller/good.py": (
                    "from bridge.bridge__shared import Alias, wrap\n"
                ),
                "caller/caller__public.py": "pass\n",
            }
        )
        self.assertEqual(0, result.returncode, result.stderr)

    def test_web_forwarding_uses_the_exported_and_original_names(self):
        frontend = ROOT / (
            "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEA"
            "TURE_IWE_CONSOLE_FRONTEND"
        )
        if shutil.which("node") is None or not all(
            (frontend / "node_modules" / name / "package.json").is_file()
            for name in ("svelte", "typescript")
        ):
            self.skipTest("Framework-local web parsers are unavailable")
        result = _lint(
            {
                "owner/private.ts": "export type Original = number;\n",
                "owner/owner__shared.ts": (
                    "export type { Original } from './private';\n"
                ),
                "bridge/bridge__shared.ts": (
                    "import type { Original as Local } from "
                    "'../owner/owner__shared';\nexport type { Local as "
                    "Alias };\n"
                ),
                "caller/view.svelte": (
                    '<script lang="ts">import type { Alias } from '
                    '"../bridge/bridge__shared";</script>'
                ),
                "caller/caller__shared.py": "pass\n",
            }
        )
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("caller/view.svelte:1:", result.stderr)
        self.assertIn(
            "Import Original from the defining Package's entry (owner)",
            result.stderr,
        )


class PackageEntryTest(unittest.TestCase):
    def test_package_tests_use_the_package_entry(self):
        result = _lint(
            {
                "example/entry__public.py": "NAME = 1\n",
                "example/test_support/test_support__shared.py": "NAME = 2\n",
                "example/example__tests/helpers.py": "NAME = 3\n",
                "example/example__tests/test_example.py": (
                    "from example.entry__public import NAME\n"
                    "from example.example__tests.helpers import NAME\n"
                    "from example.test_support.test_support__shared import NAME\n"
                ),
            }
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(
            "Package test entry imports (report only): 0 violations",
            result.stdout,
        )

    def test_package_test_entry_violations_are_reported_without_failing(self):
        result = _lint(
            {
                "example/entry__shared.py": "NAME = 1\n",
                "example/private.py": "NAME = 1\nVALUE = 2\n",
                "example/child/child__shared.py": "NAME = 3\n",
                "example/example__tests/nested/test_example.py": (
                    "from example.entry__shared import NAME\n"
                    "from example.private import NAME, VALUE\n"
                    "from example.child.child__shared import NAME\n"
                ),
                "example/child/child__tests/test_child.py": (
                    "from example.child.child__shared import NAME\n"
                ),
            }
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(
            "Package test entry imports (report only): 2 violations",
            result.stdout,
        )
        self.assertIn(
            "Package test entry violation: example/private.py", result.stdout
        )
        self.assertIn(
            "Package test entry violation: example/child/child__shared.py",
            result.stdout,
        )

    def test_static_gate_checks_direct_code_and_grouping_folders(self):
        result = _lint(
            {
                "missing/main.py": "pass\n",
                "missing/child/child__shared.py": "pass\n",
                "many/a__shared.py": "pass\n",
                "many/b__public.py": "pass\n",
                "group/child/child__shared.py": "",
                "marked/_bypass__shared.py": "",
                "marked/child/child__shared.py": "",
                "tests__tests/test_main.py": "pass\n",
                "test_only/fixtures__tests/unit/test_main.py": "pass\n",
                "alias/alias__pub.py": "pass\n",
                "public/public__public.py": "pass\n",
                "shared/shared__shared.py": "pass\n",
                "declarations/types.d.ts": "export type T = string;\n",
                "declarations/types.d.cts": "export type T = string;\n",
                "declarations/types.d.mts": "export type T = string;\n",
                "assets/style.css": "body {}\n",
            }
        )
        self.assertEqual(1, result.returncode, result.stderr)
        self._assert_package_entries(result.stderr)

    def _assert_package_entries(self, diagnostics):
        for folder, count in (
            ("missing", 0),
            ("many", 2),
            ("alias", 0),
            ("group", 0),
        ):
            self.assertIn(
                (
                    "Expected one __shared or __public entry in "
                    f"{folder}"
                    ", found "
                    f"{count}"
                ),
                diagnostics,
            )
        for folder in (
            "missing/child",
            "marked",
            "marked/child",
            "public",
            "shared",
            "tests__tests",
            "test_only",
            "test_only/fixtures__tests",
            "test_only/fixtures__tests/unit",
            "declarations",
            "assets",
        ):
            self.assertNotIn(f"entry in {folder},", diagnostics)

    def test_static_gate_accepts_a_single_direct_entry(self):
        result = _lint(
            {
                "example/main.py": "pass\n",
                "example/example__public.py": "pass\n",
            }
        )
        self.assertEqual(0, result.returncode, result.stderr)
