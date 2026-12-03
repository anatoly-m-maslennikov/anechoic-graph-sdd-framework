"""Verify prose extraction and the advisory scan scope."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from LAYER_1_TEST_GATES_C96 import static_check_settings
from LAYER_1_TEST_GATES_C96.source_inventory import prose_lint


class ProseLintTests(unittest.TestCase):
    def test_markdown_excludes_carrier_markup_and_quotes(self):
        prose = prose_lint.extract.markdown_prose(
            "---\nsummary: leverage;\n---\n\n"
            "```python\nleverage;\n```\n\n~~~python\nleverage;\n~~~\n\n"
            "> leverage; YAML frontmatter\n\n"
            "Read **the** *Spec* at [this link](https://host/ensure).\n"
            "<https://host/provide> https://host/ensure `leverage;`\n\n"
            '"YAML frontmatter; leverage"\n\n'
            "## Definition of Done\n"
        )
        self.assertIn("Read the Spec at this link.", prose)
        self.assertNotIn("https://", prose)
        self.assertEqual(
            {"style": {}, "terminology": []}, prose_lint.analyze(prose)
        )

    def test_leading_blockquote_is_excluded(self):
        self.assertEqual(
            "Read the Spec.",
            prose_lint.extract.markdown_prose("> leverage;\n\nRead the Spec."),
        )

    def test_terminology_reports_its_source_separately(self):
        result = prose_lint.analyze("Read the YAML frontmatter.")
        self.assertEqual({}, result["style"])
        self.assertEqual(
            [
                {
                    "found": "YAML frontmatter",
                    "preferred": "YAML Front Matter",
                    "source": "AN-S-4821",
                }
            ],
            result["terminology"],
        )

    def test_project_paragraph_limit_catches_short_sentences_in_long_blocks(
        self,
    ):
        sentence = "Read the exact Spec, then compare its terms with the approved glossary."
        joined = " ".join([sentence] * 5)
        self.assertEqual(
            {"paragraph(>300chars)": 1}, prose_lint.analyze(joined)["style"]
        )
        self.assertEqual(
            {}, prose_lint.analyze("\n\n".join([sentence] * 5))["style"]
        )

    def test_python_docstrings_and_comments(self):
        prose = prose_lint.extract.python_prose(
            '"""Use the Atom-ID."""\n'
            "# Read the YAML frontmatter.\n"
            "# noqa: leverage;\n"
            'value = "leverage;"\n'
        )
        result = prose_lint.analyze(prose)
        self.assertEqual({}, result["style"])
        self.assertEqual(
            {"Atom ID", "YAML Front Matter"},
            {item["preferred"] for item in result["terminology"]},
        )

    def test_svelte_uses_markup_text_and_labels(self):
        script = (
            prose_lint._ROOT / prose_lint.FRONTEND / "scripts/prose-text.ts"
        )
        source = (
            "<script>const data = 'leverage;';</script>"
            "<button aria-label='Read the Spec' class='utilize'>"
            "Open the Atom</button>{#if data}<p>Resolve it</p>{/if}"
        )
        result = subprocess.run(
            ["node", str(script)],
            input=json.dumps({"test.svelte": source}),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(
            {"test.svelte": "Read the Spec\n\nOpen the Atom\n\nResolve it"},
            json.loads(result.stdout),
        )

    def test_gate_and_full_audit_scopes(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        subprocess.run(["git", "init", "-q", root], check=True)
        for relative in (
            "Spec.md",
            "09_archived/Old.md",
            "000_ANECHOIC_framework/Copy.md",
            ".anechoic_tmp/Cache.md",
            ".anechoic_runtime/Cache.md",
        ):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Read the YAML frontmatter.")
        self.assertEqual({"first-party": 1}, prose_lint.scan(root)["scanned"])
        self.assertEqual(
            {"first-party": 1, "archive": 1, "installed mirror": 1},
            prose_lint.scan(root, whole=True)["scanned"],
        )
        self.assertEqual(
            0,
            static_check_settings.run(
                "prose_writing", "warning", prose_lint.check, root
            ),
        )
