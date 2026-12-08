"""Verify borrowed inputs and Spec Binding coverage."""

import unittest

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.encapsulation_fixture import (
    scan_fixture,
)


class ReadOnlyInputTests(unittest.TestCase):
    _scan = scan_fixture

    def test_read_only_alias_crosses_imported_helper(self):
        rows = self._scan(
            {
                "api.py": """\
from .helper import change as apply

def write_atom(header, destination):
    links = header["relations"]
    apply(record=links)
    destination.write_bytes(b"atom")
""",
                "helper.py": """\
def change(*, record):
    nested = record["parent"]
    nested[0] = "changed"
""",
            },
            read_only_inputs=[{"unit": "write_atom", "parameter": "header"}],
        )
        self.assertEqual(
            [(3, "read-only-input", "violation")],
            [row[1:4] for row in rows],
        )

    def test_read_only_calls_require_declared_effects(self):
        files = {
            "api.py": """\
def publish(payload):
    relations = payload["relations"]
    relations.append("parent")
    encode(payload)
    opaque(payload)
    detached = {}
    detached["local"] = "allowed"
""",
        }
        rows = self._scan(
            files,
            read_only_inputs=[{"unit": "publish", "parameter": "payload"}],
            input_readers=[{"unit": "publish", "call": "encode"}],
            input_mutators=[{"unit": "publish", "call": "relations.append"}],
        )
        self.assertEqual(
            [
                (3, "read-only-input", "violation"),
                (5, "read-only-input", "unverified"),
            ],
            [row[1:4] for row in rows],
        )

    def test_coverage_uses_project_spec_sidecars(self):
        result = self._scan(
            {
                "api.py": "def show(header):\n    return header['id']\n",
                "api.py.spec_trace.md": "## Implements\n- AN-S-1@3\n",
                "other.py": "def other(value):\n    return value\n",
                "other.py.spec_trace.md": "## Implements\n- AN-S-2@4\n",
            },
            sources=["api.py"],
            coverage=True,
            read_only_inputs=[{"unit": "show", "parameter": "header"}],
        )
        self.assertEqual(
            {
                "bound_python_owners": 2,
                "owners_with_declared_checks": 1,
                "owners_without_declared_checks": 1,
                "verified": 1,
                "violations": 0,
                "unverified": 0,
            },
            result["summary"],
        )
        self.assertEqual([], result["spec_bindings"][1]["declared_checks"])

    def test_unbound_code_cannot_count_as_verified_spec_coverage(self):
        result = self._scan(
            {"api.py": "def show(header):\n    return header['id']\n"},
            coverage=True,
            read_only_inputs=[{"unit": "show", "parameter": "header"}],
        )
        (boundary,) = result["boundaries"]
        self.assertEqual(
            ("verified", "unverified"),
            (boundary["code_status"], boundary["status"]),
        )
