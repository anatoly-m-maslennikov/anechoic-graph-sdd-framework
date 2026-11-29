"""Native statement selection keeps SQL lexical boundaries authoritative."""

from pathlib import Path
import unittest


APP_ROOT = Path(__file__).resolve().parents[3]

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.statements import select_statement  # noqa: E402


def _utf16_position(value: str, text: str) -> int:
    return len(value[: value.index(text)].encode("utf-16-le")) // 2


class StatementTests(unittest.TestCase):
    def test_cursor_is_metadata_and_the_complete_script_is_preserved(self):
        sql = "select '😀;'; -- ;\n  select $$;$$ as value; /* ; */"
        self.assertEqual(
            sql, select_statement(sql, _utf16_position(sql, "value"))
        )

    def test_multiple_statements_remain_visible_for_native_admission(self):
        sql = "select '😀';  select 2"
        self.assertEqual(sql, select_statement(sql, _utf16_position(sql, "2")))

    def test_invalid_sql_with_a_cursor_is_preserved_for_native_admission(self):
        sql = "select 'unterminated"
        self.assertEqual(sql, select_statement(sql, 0))

    def test_only_a_top_level_trailing_view_is_omitted_for_execution(self):
        query = "SELECT '😀 VIEW TABLE' FROM atoms"
        decorated = query + " VIEW /* display */ DOCUMENT -- keep"
        self.assertEqual(query, select_statement(decorated))
        for intact in (
            query,
            "SELECT (1 VIEW DOCUMENT)",
            "SELECT 1 VIEW OTHER",
        ):
            with self.subTest(sql=intact):
                self.assertEqual(intact, select_statement(intact))

    def test_cursor_rejects_a_surrogate_interior_and_outside_text(self):
        sql = "select '😀'"
        with self.assertRaisesRegex(ValueError, "boundary"):
            select_statement(sql, _utf16_position(sql, "😀") + 1)
        with self.assertRaisesRegex(ValueError, "outside"):
            select_statement(sql, 100)
