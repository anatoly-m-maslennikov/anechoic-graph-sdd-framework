"""Verify resource paths against the Python Realization Graph."""

from functools import partial
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from LAYER_1_TEST_GATES_C96 import boundary_lint
from LAYER_1_TEST_GATES_C96.resource_obligations import (
    resource_obligations__shared as gate,
)


def _effect(unit, call, action, *, may_raise=False, **details):
    return dict(
        unit=unit, call=call, action=action, may_raise=may_raise, **details
    )


class ResourceObligationTests(unittest.TestCase):
    def _scan(self, files, operations, **options):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        layer = root / "LAYER_4_ENGINE_STUDIO_C14"
        layer.mkdir()
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
        for file, source in files.items():
            (layer / file).write_text(source, encoding="utf-8")
        resolve = partial(
            boundary_lint._request, (boundary_lint._REALIZATION, str(root))
        )
        request = dict(
            name="resource",
            sources=[f"{layer.name}/{file}" for file in files],
            entry="check",
            operations=operations,
            **options,
        )
        ((_, _, _, status, trace),) = gate.scan(root, [request], resolve)
        return status, "\n".join(trace)

    def test_inter_module_call_reports_the_exception_after_acquisition(self):
        status, trace = self._scan(
            {
                "entry.py": "from .helper import make\n\ndef check():\n    make()\n    close()\n",
                "helper.py": "def make():\n    acquire()\n    metadata()\n",
            },
            [
                _effect("make", "acquire", "acquire"),
                _effect("make", "metadata", "preserve", may_raise=True),
                _effect("check", "close", "release"),
            ],
        )
        self.assertEqual("violation", status)
        self.assertIn("helper.py:2 make acquire acquired resource", trace)
        self.assertIn("helper.py:3 make metadata may raise", trace)

    def test_finally_releases_on_return_error_and_cancellation(self):
        status, trace = self._scan(
            {
                "entry.py": """\
async def check():
    acquire()
    try:
        return await work()
    finally:
        close()
"""
            },
            [
                _effect("check", "acquire", "acquire"),
                _effect("check", "work", "preserve", may_raise=True),
                _effect("check", "close", "release"),
            ],
        )
        self.assertEqual(("pass", ""), (status, trace))

    def test_transfer_discharges_the_obligation(self):
        source = "def check():\n    acquire()\n    publish()\n"
        status, _ = self._scan(
            {"entry.py": source},
            [
                _effect("check", "acquire", "acquire"),
                _effect("check", "publish", "transfer", owner="result store"),
            ],
        )
        self.assertEqual("pass", status)

    def test_context_exit_releases_on_failure(self):
        source = "def check():\n    with open_resource():\n        work()\n"
        status, _ = self._scan(
            {"entry.py": source},
            [
                _effect("check", "open_resource", "acquire"),
                _effect("check", "work", "preserve", may_raise=True),
            ],
            contexts=[
                {
                    "unit": "check",
                    "expression": "open_resource()",
                    "releases": True,
                }
            ],
        )
        self.assertEqual("pass", status)

    def test_unknown_call_stays_unverified(self):
        status, trace = self._scan(
            {
                "entry.py": "def check(callback):\n    acquire()\n    callback()\n"
            },
            [
                _effect("check", "acquire", "acquire"),
            ],
        )
        self.assertEqual("unverified", status)
        self.assertIn("unresolved call callback", trace)
