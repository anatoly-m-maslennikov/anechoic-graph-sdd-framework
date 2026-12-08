"""Check that declarations determine visibility and authority."""

import unittest

from LAYER_1_TEST_GATES_C96.LAYER_1_TEST_GATES_C96__tests.static.source_layout.encapsulation_fixture import (
    scan_fixture,
)


class EncapsulationContractTests(unittest.TestCase):
    _scan = scan_fixture

    def test_declared_type_visibility_and_extension_points(self):
        rows = self._scan(
            {
                "records.py": """\
class StorageRecord:
    pass

class Parent:
    def step(self):
        pass

    def allowed(self):
        pass
""",
                "api.py": """\
from .records import Parent as ParentClass, StorageRecord as Record

class _Reply:
    rows: list[Record]

def fetch() -> _Reply:
    ...

class Child(ParentClass):
    def step(self):
        pass

    def allowed(self):
        pass
""",
            },
            exports=["fetch"],
            exposed_types=["_Reply"],
            extensions=[{"base": "Parent", "hooks": ["allowed"]}],
        )
        self.assertEqual(
            [
                (4, "interface-type", "violation"),
                (10, "extension-point", "violation"),
            ],
            [row[1:4] for row in rows],
        )
        self.assertIn("exposes Record", rows[0][4])

    def test_capabilities_and_nested_references_follow_declared_copy_semantics(
        self,
    ):
        rows = self._scan(
            {
                "api.py": """\
def reader(adapter):
    perform = adapter.channel.send
    return lambda: perform()

def shallow(owner):
    records = owner.records
    return clone(records)

def safe(owner):
    return snapshot(owner.records)

def scalar_snapshot(owner):
    return {**owner.records}
"""
            },
            owned_values=[
                {
                    "unit": "reader",
                    "expression": "adapter.channel",
                    "kind": "capability",
                    "capability_operations": ["send"],
                },
                {
                    "unit": "shallow",
                    "expression": "owner.records",
                    "kind": "state",
                    "mutable_children": True,
                    "shallow_copies": ["clone"],
                },
                {
                    "unit": "safe",
                    "expression": "owner.records",
                    "kind": "state",
                    "mutable_children": True,
                    "independent_copies": ["snapshot"],
                },
                {
                    "unit": "scalar_snapshot",
                    "expression": "owner.records",
                    "kind": "state",
                },
            ],
        )
        self.assertEqual(
            [
                (3, "capability-escape", "violation"),
                (7, "nested-mutable-alias", "violation"),
            ],
            [row[1:4] for row in rows],
        )
        self.assertIn("mutable children remain shared", rows[1][4])

    def test_protected_callback_and_indirect_call(self):
        rows = self._scan(
            {
                "api.py": """\
def update(callback, region):
    run = callback
    with region:
        run()
        schedule(callback)
    run()
"""
            },
            protected_callbacks=[
                {
                    "unit": "update",
                    "contexts": ["region"],
                    "callbacks": ["callback"],
                }
            ],
        )
        self.assertEqual(
            [
                (4, "protected-callback", "violation"),
                (5, "protected-callback", "unverified"),
            ],
            [row[1:4] for row in rows],
        )
