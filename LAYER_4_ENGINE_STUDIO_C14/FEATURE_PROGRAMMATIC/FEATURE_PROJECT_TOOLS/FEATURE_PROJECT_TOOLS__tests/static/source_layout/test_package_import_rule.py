"""Verify Test Package ownership without building a Realization Graph."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.test_suite__shared import (
    static_checks,
)

policy = static_checks.source_languages.test_package_access__shared
_STUDIO = "LAYER_4_ENGINE_STUDIO_C14"
_SHARED = f"{_STUDIO}/alpha/alpha__tests/alpha__tests__shared.py"
_PRIVATE = f"{_STUDIO}/alpha/alpha__tests/helper.py"


class TestPackageImportRuleTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.write(policy._REGISTRY, f'static = ["{_SHARED}"]\n')
        self.write(_SHARED, "")
        self.write(_PRIVATE, "")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def diagnostics(self):
        errors = StringIO()
        with redirect_stderr(errors):
            status = policy.check(self.root, static_checks.python_boundaries)
        return status, errors.getvalue()

    def test_own_package_and_registered_suite_entry_pass(self):
        self.write(_SHARED, "from . import helper\n")
        self.write(
            policy._SUITE,
            "from alpha.alpha__tests import alpha__tests__shared\n",
        )
        self.assertEqual((0, ""), self.diagnostics())

    def test_production_and_other_tests_cannot_import_the_package(self):
        self.write(
            f"{_STUDIO}/runtime.py", "from alpha.alpha__tests import helper\n"
        )
        self.write(
            f"{_STUDIO}/beta/beta__tests/test_beta.py",
            "from importlib import import_module as load\n"
            'load("alpha__tests.alpha__tests__shared")\n',
        )
        status, errors = self.diagnostics()
        self.assertEqual(1, status)
        self.assertIn(
            f"runtime.py:1: Test Package import denied: {_PRIVATE}", errors
        )
        self.assertIn(
            f"test_beta.py:2: Test Package import denied: {_SHARED}", errors
        )

    def test_suite_cannot_import_private_test_helpers(self):
        self.write(policy._SUITE, "from alpha.alpha__tests import helper\n")
        status, errors = self.diagnostics()
        self.assertEqual(1, status)
        self.assertIn(f"Test Package import denied: {_PRIVATE}", errors)

    def test_shared_support_is_available_only_to_test_code(self):
        shared = f"{_STUDIO}/alpha/test_support/test_support__shared.py"
        source = "from alpha.test_support import test_support__shared\n"
        self.write(shared, "")
        self.write(f"{_STUDIO}/beta/beta__tests/test_beta.py", source)
        self.assertEqual((0, ""), self.diagnostics())
        self.write(f"{_STUDIO}/runtime.py", source)
        status, errors = self.diagnostics()
        self.assertEqual(1, status)
        self.assertIn(
            f"runtime.py:1: Test Package import denied: {shared}", errors
        )

    def test_web_resolution_keeps_test_subtrees_private(self):
        source = Path(f"{_STUDIO}/alpha/alpha__tests/test.ts")
        target = Path(f"{_STUDIO}/beta/beta__tests/private.ts")
        site = {"module": "../../beta/beta__tests/private", "anchor": None}
        self.assertEqual(target, policy._web_target(source, site, {target}))
        self.assertTrue(policy._violation(source, target, ()))
        self.assertFalse(policy._violation(source, source, ()))

    def test_support_inside_a_test_package_stays_private(self):
        target = f"{_STUDIO}/alpha/alpha__tests/test_support/helper.py"
        self.write(target, "")
        self.write(
            f"{_STUDIO}/beta/beta__tests/test_beta.py",
            "from alpha.alpha__tests.test_support import helper\n",
        )
        status, errors = self.diagnostics()
        self.assertEqual(1, status)
        self.assertIn(f"Test Package import denied: {target}", errors)
