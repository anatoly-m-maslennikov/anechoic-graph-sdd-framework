from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import ScopeDeclarationError  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import parse_scope_unit_declaration  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    .FEATURE_PROJECT_TOOLS__tests__shared import PROJECT  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import read_scope_unit_declarations  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__tests \
    .scope_unit_declaration_test_support import ScopeUnitFixture  # fmt: skip

TOOLS = Path(__file__).resolve().parents[1]


class ScopeUnitDeclarationReaderTests(ScopeUnitFixture, unittest.TestCase):
    def test_formal_claim_layout_and_ambiguous_fences(self) -> None:
        source = self.declaration("demo", "CA-R-1", project=True)
        current = source.read_text(encoding="utf-8")
        self.assertIn("### Formal Claim\n\n```python\n", current)
        self.assertEqual(
            "demo", parse_scope_unit_declaration(current.encode(), source).name
        )
        for invalid in (
            current.replace("```python", "```CFEL"),
            current.replace("### Formal Claim", "### Prose Claim"),
            current + "\n```python\nextra\n```\n",
            current.rsplit("```", 1)[0],
            current.replace(
                "declare_entity(", "open('unexpected', 'w')\ndeclare_entity("
            ),
        ):
            with (
                self.subTest(invalid=invalid),
                self.assertRaises(ScopeDeclarationError),
            ):
                parse_scope_unit_declaration(invalid.encode(), source)

    def test_compatibility_python_claim_is_rejected(self) -> None:
        source = self.declaration("demo", "CA-R-1", project=True)
        current = source.read_text(encoding="utf-8")
        start = current.index("```python\n")
        old = (
            current[:start]
            + '```python\nset_value(address="Project//demo.Name", '
            'value="demo")\n```\n'
        )
        with self.assertRaises(ScopeDeclarationError):
            parse_scope_unit_declaration(old.encode(), source)

    def test_native_typed_scope_and_root(self) -> None:
        root, parent, child = self.complete_tree()

        def convert(source: Path, claim: str) -> str:
            text = source.read_text(encoding="utf-8")
            start = text.index("```python\n")
            end = text.index("\n```", start) + len("\n```")
            return text[:start] + "```python\n" + claim + "\n```" + text[end:]

        root_claim = (
            "from anechoic.model import Project\n"
            "from anechoic.formal_claims import declare_entity\n"
            'declare_entity(entity_name="demo", instance=Project(id="CA-SU-'
            '00", name="demo"))'
        )
        parent_claim = (
            "from anechoic.model import ScopeUnit\n"
            "from anechoic.formal_claims import declare_entity\n"
            'declare_entity(entity_name="PARENT", instance=ScopeUnit('
            'id="CA-SU-1", name="PARENT", label="LAYER", ordered=True, '
            'order_number=1, container="demo"))'
        )
        original = parse_scope_unit_declaration(parent.read_bytes(), parent)
        native = convert(parent, parent_claim)
        self.assertEqual(
            original, parse_scope_unit_declaration(native.encode(), parent)
        )
        self.assertEqual(
            parse_scope_unit_declaration(root.read_bytes(), root),
            parse_scope_unit_declaration(
                convert(root, root_claim).encode(), root
            ),
        )
        with_level = native.replace(
            'container="demo"', 'container="demo", structural_level=2'
        )
        self.assertEqual(
            2,
            parse_scope_unit_declaration(
                with_level.encode(), parent
            ).structural_level,
        )
        invalid = (
            parent_claim.replace(
                'entity_name="PARENT"', 'entity_name="OTHER"'
            ),
            parent_claim.replace('name="PARENT"', 'name="OTHER"'),
            parent_claim.replace("ordered=True", "ordered=False"),
            parent_claim.replace("order_number=1", "order_number=True"),
            parent_claim.replace("order_number=1", "order_number=0"),
            parent_claim.replace('container="demo"', 'container="../bad"'),
            parent_claim.replace(
                'container="demo"', 'container="demo", structural_level=-1'
            ),
            parent_claim.replace('id="CA-SU-1"', 'id=__import__("os")'),
            parent_claim + '\nprint("side effect")',
        )
        for claim in invalid:
            with (
                self.subTest(claim=claim),
                self.assertRaises(ScopeDeclarationError),
            ):
                parse_scope_unit_declaration(
                    convert(parent, claim).encode(), parent
                )
        with self.assertRaises(ScopeDeclarationError):
            parse_scope_unit_declaration(
                convert(
                    root, root_claim.replace("CA-SU-00", "CA-SU-01")
                ).encode(),
                root,
            )
        root.write_text(convert(root, root_claim))
        parent.write_text(native)
        self._assert_native_lint_and_discovery(root, parent)

    def _assert_native_lint_and_discovery(
        self, root: Path, parent: Path
    ) -> None:
        addresses, relations = (
            self.root / "addresses.json",
            self.root / "relations.json",
        )
        addresses.write_text('["Scope Unit", "Project"]')
        relations.write_text("[]")
        linter = (
            TOOLS.parent
            / "FEATURE_FORMAL_MODEL_ENGINE/lint_python_model_claim__pub.py"
        )
        lint = subprocess.run(
            [
                sys.executable,
                "-B",
                str(linter),
                str(parent),
                str(root),
                "--addresses",
                str(addresses),
                "--relations",
                str(relations),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(0, lint.returncode, lint.stderr)
        result = read_scope_unit_declarations(self.root, self.control.name)
        self.assertEqual({"demo", "PARENT", "CHILD"}, set(result.by_name))

    def test_discovers_current_sources_and_derives_all_paths(self) -> None:
        root_source, parent_source, child_source = self.complete_tree()
        result = read_scope_unit_declarations(self.root, self.control.name)

        self.assertEqual(result.root.name, "demo")
        self.assertEqual(
            tuple(result.paths),
            tuple(sorted((root_source, parent_source, child_source))),
        )
        self.assertEqual(set(result.by_name), {"demo", "PARENT", "CHILD"})
        self.assertEqual(len(result.digest), 64)
        self.assertEqual(
            set(result.source_pins),
            {
                source.relative_to(self.root).as_posix()
                for source in (root_source, parent_source, child_source)
            },
        )
        rows = {
            row["scope_unit_name"]: row
            for row in result.as_structure()["scope_units"]
        }
        self.assertEqual(
            rows["demo"],
            {
                "scope_unit_name": "demo",
                "parent": "PROJECT",
                "scope_unit_id": None,
                "scope_unit_label": None,
                "scope_unit_type": "Unordered",
                "admitted_role_forms": (),
                "authority_path": ".anechoic_demo",
                "delivery_path": ".",
            },
        )
        self.assertEqual(
            rows["PARENT"]["authority_path"],
            ".anechoic_demo/CA-SU-1_LAYER_1_PARENT",
        )
        self.assertEqual(rows["PARENT"]["delivery_path"], "LAYER_1_PARENT")
        self.assertEqual(
            rows["CHILD"]["authority_path"],
            ".anechoic_demo/CA-SU-1_LAYER_1_PARENT/CA-SU-2_FEATURE_CHILD",
        )
        self.assertEqual(
            rows["CHILD"]["delivery_path"], "LAYER_1_PARENT/FEATURE_CHILD"
        )

    def test_structure_topics_follow_discovered_names(self) -> None:
        root, parent, child = self.complete_tree()
        import re

        def topic(path, value):
            path.write_text(
                re.sub(
                    r"(?m)^  active: .*$",
                    f'  active: "{value}"',
                    path.read_text(),
                )
            )

        root.write_text(
            root.read_text()
            .replace('entity_name="demo"', 'entity_name="anechoic"')
            .replace('name="demo"', 'name="anechoic"')
        )
        parent.write_text(
            parent.read_text().replace(
                'container="demo"', 'container="anechoic"'
            )
        )
        topic(root, "ANECHOIC_STRUCTURE")
        topic(parent, "ANECHOIC_STRUCTURE/PARENT")
        topic(child, "ANECHOIC_STRUCTURE/PARENT/CHILD")
        delegation = child.parent / "CA-R-4-delegation.md"
        raw = (
            child.read_text()
            .replace("CA-R-3", "CA-R-4")
            .replace("form: Scope Unit Declaration", "form: Scope Delegation")
        )
        raw = (
            raw[: raw.index("### Formal Claim")]
            + "### Prose Claim\n\nDelegated responsibility.\n"
        )
        delegation.write_text(
            raw.replace("---\n", "---\ncontainer:\n  scope_unit: CA-SU-1\n", 1)
        )
        self.assertEqual(
            {"anechoic", "PARENT", "CHILD"},
            set(
                read_scope_unit_declarations(
                    self.root, self.control.name
                ).by_name
            ),
        )
        delegation.write_text(
            delegation.read_text().replace(
                "ANECHOIC_STRUCTURE/PARENT/CHILD",
                "ANECHOIC_STRUCTURE/WRONG/CHILD",
            )
        )
        with self.assertRaisesRegex(
            ScopeDeclarationError, "contradicts declared containment"
        ):
            read_scope_unit_declarations(self.root, self.control.name)
        delegation.unlink()
        child.write_text(
            child.read_text().replace(
                "ANECHOIC_STRUCTURE/PARENT/CHILD",
                "ANECHOIC_STRUCTURE/WRONG/CHILD",
            )
        )
        with self.assertRaisesRegex(
            ScopeDeclarationError, "contradicts declared containment"
        ):
            read_scope_unit_declarations(self.root, self.control.name)

    def test_prefixed_active_subjects_roundtrip_while_claims_stay_local(
        self,
    ) -> None:
        root_source = self.declaration(
            "anechoic",
            "CA-R-1",
            source=self.control / "CA-R-1-anechoic.md",
            project=True,
            project_name="anechoic",
        )
        parent_source = self.declaration(
            "PARENT",
            "CA-R-2",
            scope_id="CA-SU-1",
            label="LAYER",
            ordered=True,
            order_number=1,
            parent=PROJECT,
            project_name="anechoic",
        )
        child_source = self.declaration(
            "CHILD",
            "CA-R-3",
            source=self.control
            / "CA-SU-1_LAYER_1_PARENT"
            / "04_requirement"
            / "child.md",
            scope_id="CA-SU-2",
            label="FEATURE",
            parent="PARENT",
            project_name="anechoic",
        )

        for source, local_subject in (
            (root_source, "Project//anechoic"),
            (parent_source, "Scope Unit//PARENT"),
            (child_source, "Scope Unit//CHILD"),
        ):
            text = source.read_text(encoding="utf-8")
            self.assertIn(
                f'active: "ANECHOIC_STRUCTURE <+ {local_subject}"', text
            )
            self.assertIn(
                f'entity_name="{local_subject.split("//", 1)[1]}"',
                text.split("## Claim", 1)[1],
            )
            self.assertNotIn("ANECHOIC", text.split("## Claim", 1)[1])
            parsed = parse_scope_unit_declaration(text.encode(), source)
            self.assertEqual(parsed.name, local_subject.split("//", 1)[1])

    def test_legacy_bare_active_subject_remains_compatible(self) -> None:
        source = self.declaration(
            "UNIT",
            "CA-R-2",
            scope_id="CA-SU-2",
            parent=PROJECT,
            project_name="anechoic",
        )
        raw = source.read_text(encoding="utf-8").replace(
            "ANECHOIC_STRUCTURE <+ Scope Unit//UNIT",
            "Scope Unit//UNIT",
        )
        source.write_text(raw, encoding="utf-8")

        self.assertEqual(
            parse_scope_unit_declaration(source.read_bytes(), source).name,
            "UNIT",
        )

    def test_current_main_subject_replaces_legacy_active_subject(self) -> None:
        source = self.declaration(
            "UNIT",
            "CA-R-2",
            scope_id="CA-SU-2",
            parent=PROJECT,
            project_name="anechoic",
        )
        source.write_text(
            source.read_text(encoding="utf-8")
            .replace(
                "subjects:\n  active:",
                "topics:\n  main_subject:",
            )
            .replace("\n  passive: []", ""),
            encoding="utf-8",
        )

        self.assertEqual(
            parse_scope_unit_declaration(source.read_bytes(), source).name,
            "UNIT",
        )

    def test_formal_identity_allows_missing_but_not_ambiguous_main_subject(
        self,
    ) -> None:
        source = self.declaration(
            "UNIT",
            "CA-R-2",
            scope_id="CA-SU-2",
            parent=PROJECT,
            project_name="anechoic",
        )
        current = source.read_text(encoding="utf-8")
        missing = current.replace(
            'subjects:\n  active: "ANECHOIC_STRUCTURE <+ Scope Unit//UNIT"\n  '
            "passive: []\n",
            "",
        )
        equal_aliases = current.replace(
            "subjects:\n",
            'topics:\n  main_subject: "ANECHOIC_STRUCTURE <+ Scope Unit//'
            'UNIT"\nsubjects:\n',
        )
        ambiguous = equal_aliases.replace(
            'main_subject: "ANECHOIC_STRUCTURE <+ Scope Unit//UNIT"',
            'main_subject: "ANECHOIC_STRUCTURE <+ Scope Unit//OTHER"',
        )
        invalid_current = current.replace(
            "subjects:\n",
            "topics:\n  main_subject: 1\nsubjects:\n",
        )

        self.assertEqual(
            "UNIT", parse_scope_unit_declaration(missing.encode(), source).name
        )
        self.assertEqual(
            "UNIT",
            parse_scope_unit_declaration(equal_aliases.encode(), source).name,
        )
        with self.assertRaisesRegex(
            ScopeDeclarationError, "invalid declaration carrier"
        ):
            parse_scope_unit_declaration(ambiguous.encode(), source)
        with self.assertRaisesRegex(
            ScopeDeclarationError, "invalid declaration carrier"
        ):
            parse_scope_unit_declaration(invalid_current.encode(), source)

    def test_prefixed_active_subject_wrong_branch_refuses(self) -> None:
        source = self.declaration(
            "UNIT",
            "CA-R-2",
            scope_id="CA-SU-2",
            parent=PROJECT,
            project_name="anechoic",
        )
        source.write_text(
            source.read_text(encoding="utf-8").replace(
                "ANECHOIC_STRUCTURE <+ Scope Unit//UNIT",
                "ANECHOIC_MODEL <+ Scope Unit//UNIT",
            ),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ScopeDeclarationError, "namespace branch"):
            parse_scope_unit_declaration(source.read_bytes(), source)

    def test_named_structure_namespace_is_read_without_changing_the_source(
        self,
    ) -> None:
        source = self.declaration(
            "UNIT",
            "CA-R-2",
            scope_id="CA-SU-2",
            parent=PROJECT,
            project_name="anechoic",
        )
        carrier = source.read_bytes().replace(
            b"ANECHOIC_STRUCTURE <+ Scope Unit//UNIT",
            b"PROJECT STRUCTURE//ANECHOIC <+ Scope Unit//UNIT",
        )
        self.assertEqual(
            "UNIT", parse_scope_unit_declaration(carrier, source).name
        )
        with self.assertRaisesRegex(ScopeDeclarationError, "namespace branch"):
            parse_scope_unit_declaration(
                carrier.replace(b"PROJECT STRUCTURE//", b"MODEL//"), source
            )


if __name__ == "__main__":
    unittest.main()
