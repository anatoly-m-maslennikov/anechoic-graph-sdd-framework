"""Keep the native EP15 SQL identical to its owning Lean declaration."""

from pathlib import Path
from unittest import TestCase

from ..formal_work import PENDING_SQL


class FormalWorkBinding(TestCase):
    def test_native_pending_sql_equals_the_declared_query(self):
        relative = (
            Path(__file__)
            .resolve()
            .parents[1]
            .relative_to(Path(__file__).resolve().parents[3])
        )
        root = Path(__file__).resolve().parents[3]
        source = (
            root
            / "_anechoic_anechoic"
            / relative.parent
            / "_SPEC/FORMAL_LEAN/programmatic-beta-endpoints"
            / "RuntimeHashDiscoveryPerBuilder.lean"
        )
        body = source.read_text(encoding="utf-8")
        expected = (
            body.split("def pending_formal_work_sql : SqlStatement :=", 1)[1]
            .split('r#"', 1)[1]
            .split('"#', 1)[0]
        )
        self.assertEqual(PENDING_SQL, expected)
