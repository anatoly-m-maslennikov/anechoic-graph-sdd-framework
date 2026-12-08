"""Static analysis for source comments and regression tests for the purge."""

import unittest

from LAYER_1_TEST_GATES_C96.source_inventory import (
    source_inventory__shared as lint,
)

UNCONSUMED_COMMENT = "unconsumed comment"


class SourceCommentsTests(unittest.TestCase):
    def test_python_purge_keeps_strings_and_directives(self):
        source = (
            "#!/usr/bin/env python3\r\n# coding: utf-8\r\n"
            "# prose\r\nvalue = 'literal # text'  # inline prose\r\n"
            "# fmt: skip\r\n"
            f"# {UNCONSUMED_COMMENT}\r\n"
            "# import-graph: previous-image with a suffix\r\n"
            "# import-graph: previous-image\r\n"
            "from other import value  # noqa: F401\r\n"
        )
        edits = lint.remove_line_comments(source, lint.python_comments(source))
        for start, end, replacement in reversed(edits):
            source = source[:start] + replacement + source[end:]
        self.assertEqual(
            "#!/usr/bin/env python3\r\n# coding: utf-8\r\n"
            "value = 'literal # text'\r\n"
            "# fmt: skip\r\n"
            "# import-graph: previous-image\r\n"
            "from other import value  # noqa: F401\r\n",
            source,
        )

    def test_docker_purge_keeps_build_directives(self):
        source = (
            "# syntax=docker/dockerfile:1\n"
            f"# {UNCONSUMED_COMMENT}\n"
            "# ordinary comment\n"
            "FROM python:3.12\n"
        )
        removed = lint.docker_comments(lint.Path("Dockerfile"), source)
        self.assertEqual(
            [f"# {UNCONSUMED_COMMENT}", "# ordinary comment"],
            [source[start:end] for start, end in removed],
        )

    def web_fixture(self):
        source = (
            "<script>\n// @ts-nocheck\n"
            "// eslint-disable-line\n"
            f"// {UNCONSUMED_COMMENT}\n"
            'let url = "🙂 https://example.org"; // prose\n'
            "let slash = /https?:\\/\\//;\n</script>\n"
            "<p>{url}<!-- svelte-ignore a11y_missing_attribute -->{slash}</p>\n"
            f"<style>/* {UNCONSUMED_COMMENT} */\n"
            "/* prose */ p { color: red; }</style>\n"
        )
        edits, css_edits, ts_edits = lint.web_edits(
            lint.ROOT,
            [
                {"path": "Fixture.svelte", "source": source},
                {
                    "path": "fixture.css",
                    "source": "a { color: red/* separate */blue; }",
                },
                {
                    "path": "fixture.ts",
                    "source": "// eslint-disable-line\n"
                    "const value = 1; // prose\n",
                },
            ],
        )
        return source, edits, css_edits, ts_edits

    def test_web_purge_keeps_syntax_and_directives(self):
        source, edits, css_edits, ts_edits = self.web_fixture()
        self.assertEqual([(14, 28, None)], css_edits)
        self.assertEqual(4, len(edits))
        self.assertEqual(1, len(ts_edits))
        for start, end, replacement in sorted(edits, reverse=True):
            source = source[:start] + replacement + source[end:]
        ts_source = "// eslint-disable-line\nconst value = 1; // prose\n"
        for start, end, replacement in reversed(ts_edits):
            ts_source = ts_source[:start] + replacement + ts_source[end:]
        self.assertNotIn("prose", source)
        self.assertIn("// @ts-nocheck", source)
        self.assertIn("// eslint-disable-line", source)
        self.assertNotIn(UNCONSUMED_COMMENT, source)
        self.assertIn("<!-- svelte-ignore a11y_missing_attribute -->", source)
        self.assertIn('"🙂 https://example.org"', source)
        self.assertIn("/https?:\\/\\//", source)
        self.assertIn(
            "<p>{url}<!-- svelte-ignore a11y_missing_attribute -->{slash}</p>",
            source,
        )
        self.assertIn("// eslint-disable-line", ts_source)
        self.assertNotIn("prose", ts_source)
