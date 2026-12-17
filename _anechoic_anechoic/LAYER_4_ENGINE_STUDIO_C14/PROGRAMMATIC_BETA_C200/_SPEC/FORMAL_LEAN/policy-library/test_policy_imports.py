"""Check that Policy Drafts enter the generated Spec validation library."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from verify import policy_sources, rule_libraries


class PolicyImports(unittest.TestCase):
    def setUp(self):
        storage = TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        self.drafts = Path(storage.name)

    def policy(self, slug, details, *, atom_id=1, owner="C200"):
        atom = self.drafts / f"AN-S-{atom_id}@1-draft-SWE-POLICY--{slug}.md"
        atom.write_text(
            f"---\nAtom Family: SPEC\nContext:\n  Template: policy\n"
            f"Relations:\n  IS_CONTAINED_BY: {owner}\nState:\n  Status: draft\n---\n"
            f"\n## Details\n\n{details}\n"
        )

    def test_discovers_new_policies_and_sorts_imports(self):
        self.policy("a-consumer", "```lean\nimport Policies.z_provider\n#guard available\n```")
        self.policy("z-provider", "```lean\ndef available := true\n```")
        self.policy("prose-only", "A Policy with no Lean block.")
        libraries = rule_libraries({}, policy_sources(self.drafts))
        self.assertEqual(libraries["Policies"], "import Policies.a_consumer\nimport Policies.z_provider\n")
        self.assertLess(list(libraries).index("Policies/z_provider"), list(libraries).index("Policies/a_consumer"))
        self.assertNotIn("Policies/prose_only", libraries)

    def test_rejects_duplicate_or_foreign_policy_modules(self):
        self.policy("duplicate", "```lean\ndef value := true\n```")
        self.policy("duplicate", "```lean\ndef value := false\n```", atom_id=2)
        with self.assertRaisesRegex(ValueError, "duplicate Policy module"):
            policy_sources(self.drafts)
        self.policy("foreign", "```lean\ndef value := true\n```", atom_id=0, owner="C213")
        with self.assertRaisesRegex(ValueError, "expected a C200 Policy Draft"):
            policy_sources(self.drafts)

    def test_rejects_missing_or_cyclic_rule_imports(self):
        with self.assertRaisesRegex(ValueError, "unknown rule import Policies/missing"):
            rule_libraries({}, {"Policies/test": "import Policies.missing\n"})
        with self.assertRaisesRegex(ValueError, "Rule import cycle"):
            rule_libraries(
                {"BehaviorTraits/test": "import Policies.test\n"},
                {"Policies/test": "import BehaviorTraits.test\n"},
            )

    def test_rejects_unclosed_lean_block(self):
        self.policy("broken", "```lean\ndef value := true")
        with self.assertRaisesRegex(ValueError, "expected a closed, nonempty Lean block"):
            policy_sources(self.drafts)
