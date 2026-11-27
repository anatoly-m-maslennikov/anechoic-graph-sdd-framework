"""Focused structural cases for formal Graph Rule body validation."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.VALIDATE_ATOMS \
    .validate_atoms_workers.validate_atoms_workers__shared \
    import (  # noqa: E402
    validate_graph_rule_body,
    validated_graph_rule_payload,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.VALIDATE_ATOMS \
    .validate_atoms_workers.validate_atoms_workers__tests \
    .graph_rule_body_test_support import (  # noqa: E402
    Recorder,
)
# fmt: on


class EncodeTrap(str):
    def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
        raise AssertionError("oversized body must be rejected before encoding")


WHITELIST = """# Summary
Allow evaluation links.

```yaml
graph_rule_type: whitelist
applies_to:
  relation_type: evaluation_for
condition:
  source:
    - "Entity/Node/Continuant/Atom/Content Role: Evaluation"
  target:
    - "Entity/Node/Continuant/Atom/Content Role: Requirement"
```
"""


class GraphRuleBodyTests(unittest.TestCase):
    def validate(self, body: str) -> Recorder:
        check = Recorder()
        validate_graph_rule_body(body, check)  # type: ignore[arg-type]
        return check

    def test_declared_whitelist_shape_passes(self) -> None:
        check = self.validate(WHITELIST)
        self.assertEqual(check.findings, [])
        self.assertEqual(check.gaps, [])

    def test_endpoint_syntax_accepts_notation_and_rejects_bad_operators(
        self,
    ) -> None:
        original = "Entity/Node/Continuant/Atom/Content Role: Evaluation"
        for expression in (
            "Part {1}+>{2..4} Whole",
            "Entity/(.Color:Blue)",
            "@(Entity.Property)",
            "Entity.Property[Text]{2}",
        ):
            with self.subTest(expression=expression):
                self.assertFalse(
                    self.validate(
                        WHITELIST.replace(original, expression)
                    ).findings
                )
        for expression in ("Part -> Whole", "Entity/(.Color)", "Entity{4..2}"):
            with self.subTest(expression=expression):
                self.assertTrue(
                    self.validate(
                        WHITELIST.replace(original, expression)
                    ).findings
                )

    def test_extraction_returns_validated_payload_and_exact_carrier_text(
        self,
    ) -> None:
        check = Recorder()
        extracted = validated_graph_rule_payload(
            WHITELIST,
            check,  # type: ignore[arg-type]
        )
        self.assertEqual(check.findings, [])
        self.assertIsNotNone(extracted)
        assert extracted is not None
        self.assertEqual(extracted.summary, "Allow evaluation links.\n\n")
        self.assertEqual(
            extracted.operative_block,
            "```yaml\n" + WHITELIST.split("```yaml\n", 1)[1],
        )
        self.assertEqual(
            extracted.operative_yaml,
            WHITELIST.split("```yaml\n", 1)[1].split("```", 1)[0],
        )
        self.assertEqual(extracted.payload["graph_rule_type"], "whitelist")

    def test_extraction_preserves_crlf_and_opaque_default_value(self) -> None:
        body = (
            WHITELIST.replace("```yaml", "~~~~yaml")
            .replace("```", "~~~~")
            .replace("\n", "\r\n")
        )
        body = body.replace(
            "condition:\r\n",
            "default_value:\r\n  opaque: 2026-10-20\r\ncondition:\r\n",
        )
        check = Recorder()
        extracted = validated_graph_rule_payload(
            body,
            check,  # type: ignore[arg-type]
        )
        self.assertEqual(check.findings, [])
        assert extracted is not None
        self.assertEqual(extracted.summary, "Allow evaluation links.\r\n\r\n")
        self.assertTrue(extracted.operative_block.startswith("~~~~yaml\r\n"))
        self.assertTrue(extracted.operative_block.endswith("~~~~\r\n"))
        self.assertIn(
            "default_value:\r\n  opaque: 2026-10-20\r\n",
            extracted.operative_yaml,
        )
        self.assertEqual(
            str(extracted.payload["default_value"]["opaque"]), "2026-10-20"
        )

    def test_optional_support_sections_are_valid_in_either_order_or_empty(
        self,
    ) -> None:
        variants = (
            WHITELIST + "\n## Semantics\nUseful explanation.\n",
            WHITELIST + "\n## Details\nUseful support.\n",
            WHITELIST + "\n## Details\n\n## Semantics\n\n",
            WHITELIST + "\n## Semantics\n\n## Details\n\n",
        )
        for body in variants:
            with self.subTest(body=body):
                check = self.validate(body)
                self.assertEqual(check.findings, [])
                self.assertEqual(check.gaps, [])

    def test_nested_support_headings_and_fenced_examples_are_nonoperative(
        self,
    ) -> None:
        body = (
            WHITELIST
            + """
## Details
### Supporting example
```yaml
graph_rule_type: blacklist
applies_to: {}
condition: {}
```
### More support
No operative change.
"""
        )
        check = Recorder()
        extracted = validated_graph_rule_payload(
            body,
            check,  # type: ignore[arg-type]
        )
        self.assertEqual(check.findings, [])
        assert extracted is not None
        self.assertEqual(extracted.payload["graph_rule_type"], "whitelist")
        self.assertEqual(
            extracted.operative_block,
            "```yaml\n" + WHITELIST.split("```yaml\n", 1)[1],
        )

    def test_crlf_support_docs_do_not_change_extracted_source_slices(
        self,
    ) -> None:
        base = validated_graph_rule_payload(
            WHITELIST,
            Recorder(),  # type: ignore[arg-type]
        )
        body = (
            WHITELIST.replace("\n", "\r\n")
            + "\r\n## Semantics\r\nSupport.\r\n"
        )
        documented = validated_graph_rule_payload(
            body,
            Recorder(),  # type: ignore[arg-type]
        )
        assert base is not None and documented is not None
        self.assertEqual(
            documented.summary, base.summary.replace("\n", "\r\n")
        )
        self.assertEqual(
            documented.operative_yaml,
            base.operative_yaml.replace("\n", "\r\n"),
        )
        self.assertEqual(
            documented.operative_block,
            base.operative_block.replace("\n", "\r\n"),
        )

    def test_forbidden_duplicate_unknown_and_pre_block_sections_fail(
        self,
    ) -> None:
        invalid = (
            WHITELIST + "\n## Scope\nSeparate scope.\n",
            WHITELIST + "\n## Claim\nAnother claim.\n",
            WHITELIST + "\n## Substance\nAnother substance.\n",
            WHITELIST + "\n## Details\nOne.\n## Details\nTwo.\n",
            WHITELIST + "\n## Semantics\nOne.\n## Other\nUnsupported.\n",
            WHITELIST.replace(
                "Allow evaluation links.\n\n```yaml",
                "Allow evaluation links.\n\n## Details\nPre-block.\n\n```yaml",
            ),
            WHITELIST + "\nUnsectioned trailing prose.\n",
        )
        for body in invalid:
            with self.subTest(body=body):
                check = self.validate(body)
                self.assertTrue(check.findings)


if __name__ == "__main__":
    unittest.main()
