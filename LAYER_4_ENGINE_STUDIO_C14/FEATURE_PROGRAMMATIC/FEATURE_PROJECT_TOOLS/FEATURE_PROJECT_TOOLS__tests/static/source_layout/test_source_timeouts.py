"""Test the timeout policy's Python syntax checks."""

import ast
import unittest

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.source_inventory.\
    source_timeouts import _violations  # fmt: skip


class SourceTimeoutTests(unittest.TestCase):
    def test_rejects_literal_defaults_arguments_and_deadlines(self):
        source = """from asyncio import wait_for as await_job
import subprocess
import time

def run(timeout=30):
    subprocess.run(["tool"], timeout=30)
    await_job(job, 3 * 10)
    deadline = time.monotonic() + 1
    worker.join(1)
    limits = {"timeout_seconds": 5}
    parser.add_argument("--build-timeout", default=600)
"""
        findings = [
            value.lineno for value, _ in _violations(ast.parse(source))
        ]
        self.assertEqual(sorted(findings), [5, 6, 7, 8, 9, 10, 11])

    def test_accepts_seed_limits_and_non_timeout_numbers(self):
        source = """from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout
subprocess.run(["tool"], timeout=runtime_timeout("work"))
wait = runtime_timeout("request")
await_job(job, timeout=wait)
watcher.changes(timeout=0.1)
worker.join(runtime_timeout("shutdown"))
parser.add_argument("--build-timeout", type=float)
assert count < 30
"""
        self.assertEqual(list(_violations(ast.parse(source))), [])
