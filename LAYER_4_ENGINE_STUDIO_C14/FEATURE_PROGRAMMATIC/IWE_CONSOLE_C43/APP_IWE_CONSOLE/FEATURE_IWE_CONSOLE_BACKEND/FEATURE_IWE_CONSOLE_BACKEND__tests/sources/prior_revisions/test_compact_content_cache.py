from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (  # noqa: E402
    compile_content_schema,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (  # noqa: E402
    parse_content,
    source_markdown,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
    materialize,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    canonical,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.source_row__pub import (
    atom,
)  # noqa: E402

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.\
    FEATURE_IWE_CONSOLE_BACKEND__tests.schema.content_schema_fixture \
    import (
        RMED_CLAIM,
        SUMMARY_CLAIM,
        python_claim_body,
    )  # fmt: skip


APP_ROOT = Path(__file__).resolve().parents[5]


class CompactContentCacheTests(unittest.TestCase):
    @staticmethod
    def schema():
        declaration_body = python_claim_body(f"{RMED_CLAIM}\n{SUMMARY_CLAIM}")
        return compile_content_schema(
            [
                {
                    "ref": "CA-R-1",
                    "version": 1,
                    "source_path": "model/CA-R-1.md",
                    "role": "Requirement",
                    "form": "Declaration",
                    "status_group": "Current",
                    "_content_bytes": declaration_body.encode("utf-8"),
                    "content_properties_json": parse_content(
                        declaration_body, tolerate_duplicate_siblings=True
                    ),
                }
            ]
        )

    @staticmethod
    def row(body: str, *, compact: bool) -> dict:
        row = {
            "role": "Requirement",
            "form": "Rule",
            "content_markdown": body,
            "content_properties_json": parse_content(
                body, tolerate_duplicate_siblings=True, compact=compact
            ),
        }
        if compact:
            row["_content_bytes"] = row.pop("content_markdown").encode("utf-8")
        return row

    def test_source_rows_omit_section_copies_but_public_parser_keeps_them(
        self,
    ) -> None:
        body = "## Summary\n\nShort.\n"
        public = parse_content(body)
        compact = parse_content(body, compact=True)

        self.assertIn("section_markdown", public[0])
        self.assertIn("direct_markdown", public[0])
        self.assertNotIn("section_markdown", compact[0])
        self.assertNotIn("direct_markdown", compact[0])
        self.assertEqual(
            (0, 1, 3),
            tuple(
                compact[0][key]
                for key in ("_start_line", "_body_start_line", "_end_line")
            ),
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "atom.md"
            parsed = atom(
                path,
                root,
                {},
                {"atom_id": "CA-R-1", "version": 1},
                body,
                "Current",
            )
        self.assertNotIn(
            "section_markdown", parsed["content_properties_json"][0]
        )
        self.assertNotIn(
            "direct_markdown", parsed["content_properties_json"][0]
        )

    def test_compact_records_match_full_values_and_hash_with_claim_variants(
        self,
    ) -> None:
        body = """## Summary

Short.

## Claim

Legacy prose.

### Formal Claim

```python
property_rule(address='Atom.Header.Status', value_format='string', values='1')
```

### Unregistered Heading

Keep this prose.
"""
        schema = self.schema()
        full = schema.values(self.row(body, compact=False))
        compact = schema.values(self.row(body, compact=True))

        self.assertEqual(full, compact)
        self.assertEqual(canonical(full), canonical(compact))
        self.assertIn(
            "Legacy prose.", compact["content.claim.prose_claim"] or ""
        )
        self.assertIn(
            "### Unregistered Heading",
            compact["content.claim.prose_claim"] or "",
        )
        self.assertEqual(
            (
                "```python\nproperty_rule(address='Atom.Header.Status', "
                "value_format='string', values='1')\n```"
            ),
            compact["content.claim.formal_claim"],
        )

        public = {
            "role": "Requirement",
            "form": "Rule",
            "content_markdown": body,
            "content_properties_json": parse_content(body),
        }
        self.assertEqual(full, schema.values(public))

    def test_compact_legacy_prose_preserves_parser_newlines_and_fences(
        self,
    ) -> None:
        body = (
            "## Claim\r\n\r\nLegacy\vvertical\fpage.\r\n\r\n"
            "### Formal Claim\r\n\r\n```python\r\n"
            "property_rule(address='Atom.Header.ID', value_format='string', "
            "values='1')\r\n"
            "```\r\n\r\n### Note\r\n\r\nKeep.\r"
        )
        schema = self.schema()
        full = schema.values(self.row(body, compact=False))
        compact = schema.values(self.row(body, compact=True))

        self.assertEqual(full, compact)
        self.assertIn(
            "Legacy\vvertical\fpage.",
            compact["content.claim.prose_claim"] or "",
        )
        self.assertIn(
            "### Note\r\n\r\nKeep.", compact["content.claim.prose_claim"] or ""
        )

    def test_utf8_cache_keeps_private_bytes_and_preserves_public_content_and_hash(
        self,
    ) -> None:
        root = Path("/fixture")
        body = (
            "## Summary\r\n\r\nПривет — UTF-8 ✓\r\n\r\n## Claim\r\n\r\n"
            "```python\r\n"
            "property_rule(address='Atom.Header.ID', value_format='string', "
            "values='1')\r\n```\r\n"
        )
        header = {"atom_id": "CA-R-UTF8", "relations": {}}
        view = {
            "atom_id": "CA-R-UTF8",
            "version": 1,
            "status": "Active",
            "content_role": "Requirement",
            "type": "Rule",
            "tier": 1,
        }
        byte_row = atom(
            root / "utf8.md",
            root,
            header,
            view,
            body.encode("utf-8"),
            "Current",
        )
        legacy_row = dict(byte_row)
        legacy_row["content_markdown"] = legacy_row.pop(
            "_content_bytes"
        ).decode("utf-8")

        self.assertNotIn("content_markdown", byte_row)
        self.assertEqual(body.encode("utf-8"), byte_row["_content_bytes"])
        self.assertEqual(body, source_markdown(byte_row))
        self.assertEqual(
            legacy_row["content_properties_json"],
            byte_row["content_properties_json"],
        )

        byte_public, _ = materialize([byte_row], [])
        legacy_public, _ = materialize([legacy_row], [])
        self.assertNotIn("content_markdown", byte_public[0])
        self.assertEqual(body, source_markdown(byte_public[0]))
        self.assertEqual(byte_public[0]["hash"], legacy_public[0]["hash"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
