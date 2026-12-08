"""Check which writes to private Python attributes are reported."""

import ast
import unittest

from LAYER_1_TEST_GATES_C96.source_inventory.\
    encapsulation_access import diagnostics  # fmt: skip


def writes(tree):
    return [
        (line, column, name)
        for line, column, kind, name in diagnostics(tree)
        if kind == "private-write"
    ]


class WriteEncapsulationTests(unittest.TestCase):
    def test_accepts_owner_writes_and_public_method_calls(self):
        tree = ast.parse("""\
class Cart:
    _count = 0

    def add(this, item):
        this._items.append(item)
        this._items[0] = item
        object.__setattr__(this, "_dirty", True)

    @classmethod
    def count_cart(kind):
        kind._count += 1

    @staticmethod
    def reset_count():
        Cart._count = 0

cart.add(1)
value = cart._count
""")
        self.assertEqual([], writes(tree))

    def test_reports_writes_through_a_foreign_receiver(self):
        tree = ast.parse("""\
class Other:
    def alter(self, cart):
        self._cart._items.clear()
        cart._items[0] = 1

    @staticmethod
    def change(cart):
        cart.__dirty = True

Cart._count += 1
del cart._items[0]
setattr(cart, "_items", [])
object.__setattr__(cart, "_dirty", False)
""")
        actual = [(line, name) for line, _, name in writes(tree)]
        self.assertEqual(
            [
                (3, "_items"),
                (4, "_items"),
                (8, "__dirty"),
                (10, "_count"),
                (11, "_items"),
                (12, "_items"),
                (13, "_dirty"),
            ],
            actual,
        )

    def test_nested_function_has_no_method_write_permission(self):
        tree = ast.parse("""\
class Cart:
    async def refresh(self):
        self._items.clear()
        def update():
            self._items.clear()
        update()
""")
        self.assertEqual([(5, 13, "_items")], writes(tree))

    def test_tracks_local_aliases_for_owner_and_foreign_mutations(self):
        tree = ast.parse("""\
class Cart:
    def add(self, item):
        owner = self
        local = owner._items
        local.append(item)

owner = cart
first = owner._items
second = first
second.append(1)
first[0] = 2
first += [3]
fresh = first
fresh = []
fresh.append(4)
""")
        actual = [(line, name) for line, _, name in writes(tree)]
        self.assertEqual(
            [(10, "_items"), (11, "_items"), (12, "_items")], actual
        )

    def test_does_not_resolve_an_assignment_inside_its_own_value(self):
        tree = ast.parse("""\
class Cart:
    _items = []

    def expose(self, result):
        result = (result, self._items)
        return result
""")
        self.assertEqual(
            [(6, 9, "mutable-reference-escape", "_items")], diagnostics(tree)
        )

    def test_detects_reference_transfers_and_accepts_copies(self):
        tree = ast.parse("""\
class Cart:
    def __init__(self, items: list[int], metadata: dict[str, int]):
        retained = items
        self._items = retained
        metadata = dict(metadata)
        self._metadata = metadata
        self._count = 1

    def snapshot(self):
        return self._items.copy(), self._count

    def expose(self, callback):
        alias = self._items
        callback(items=alias)
        return {"items": alias}
""")
        actual = [
            (line, kind, name) for line, _, kind, name in diagnostics(tree)
        ]
        self.assertEqual(
            [
                (4, "retained-mutable-input", "_items"),
                (14, "mutable-reference-escape", "_items"),
                (15, "mutable-reference-escape", "_items"),
            ],
            actual,
        )

    def test_detects_private_reads_and_calls_but_skips_module_access(self):
        tree = ast.parse("""\
import toolkit

value = cart._items
cart._rebuild()
getattr(cart, "_count")
toolkit._internal()
cart.rebuild()
""")
        actual = [
            (line, kind, name) for line, _, kind, name in diagnostics(tree)
        ]
        self.assertEqual(
            [
                (3, "private-read", "_items"),
                (4, "private-call", "_rebuild"),
                (5, "private-read", "_count"),
            ],
            actual,
        )

    def test_unpacking_does_not_share_the_container(self):
        tree = ast.parse("""\
class Cart:
    def __init__(self):
        self._rows = []
        self._options = {}

    def snapshot(self, receive):
        receive(*self._rows, **self._options)
        return [*self._rows], {**self._options}
""")
        self.assertEqual([], diagnostics(tree))
