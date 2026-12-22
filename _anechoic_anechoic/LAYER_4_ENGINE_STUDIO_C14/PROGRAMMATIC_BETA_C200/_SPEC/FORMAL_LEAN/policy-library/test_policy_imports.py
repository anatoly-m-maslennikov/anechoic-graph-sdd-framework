"""Check that Policy Drafts enter the generated Spec validation library."""
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

import behavior_traits

from verify import policy_sources, rule_libraries


LEAN = os.environ.get("LEAN") or shutil.which("lean") or "lean"


class PolicyImports(unittest.TestCase):
    def setUp(self):
        storage = TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        self.drafts = Path(storage.name)

    def policy(self, slug, details, *, atom_id=1, owner="C200", heading=None):
        atom = self.drafts / f"AN-S-{atom_id}@1-draft-SWE-POLICY--{slug}.md"
        heading = heading or ("Formal Claim" if details.startswith("```lean") else "Details")
        atom.write_text(
            f"---\nAtom Family: SPEC\nContext:\n  Template: policy\n"
            f"Relations:\n  IS_CONTAINED_BY: {owner}\nState:\n  Status: draft\n---\n"
            f"\n## Summary\n\nRule\n\n## Claim\n\nFollow the rule.\n\n## {heading}\n\n{details}\n"
        )

    def test_discovers_new_policies_and_sorts_imports(self):
        self.policy("a-consumer", "```lean\nimport Policies.z_provider\n#guard available\n```")
        self.policy("z-provider", "```lean\ndef available := true\n```")
        self.policy("prose-only", "A Policy with no Lean block.")
        libraries = rule_libraries(LEAN, {}, policy_sources(self.drafts))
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
            rule_libraries(LEAN, {}, {"Policies/test": "import Policies.missing\n"})
        with self.assertRaisesRegex(ValueError, "Rule import cycle"):
            rule_libraries(
                LEAN, {"BehaviorTraits/test": "import Policies.test\n"},
                {"Policies/test": "import BehaviorTraits.test\n"},
            )

    def test_rules_cannot_import_an_authored_spec_even_after_a_valid_import(self):
        for module in ("EndpointAccess", "EndpointContracts", "LocalSolution", "Other.ProjectSpec"):
            with self.subTest(module=module), self.assertRaisesRegex(ValueError, f"forbidden rule import {module}"):
                rule_libraries(LEAN, {"BehaviorTraits/test": f"import Lean\nimport /- comment -/ {module}\n"}, {})
        with self.assertRaisesRegex(ValueError, "Policies/test: forbidden rule import EndpointContracts"):
            rule_libraries(LEAN, {}, {"Policies/test": "module\npublic import EndpointContracts\n"})

    def test_ignores_commented_import_and_sorts_cross_rule_dependency(self):
        rules = rule_libraries(LEAN, {"BehaviorTraits/consumer": """
/- import EndpointContracts -/
import FormalSpecBackend
import Policies.provider
"""}, {"Policies/provider": "import Lean\n"})
        self.assertLess(list(rules).index("Policies/provider"), list(rules).index("BehaviorTraits/consumer"))

    def test_rejects_multiple_layouts_and_lean_in_details(self):
        self.policy("mixed", "A prose detail.\n\n## Formal Claim\n\n```lean\n#guard true\n```", heading="Details")
        with self.assertRaisesRegex(ValueError, "expected Formal Claim or prose Details"):
            policy_sources(self.drafts)

    def test_only_formal_traits_enter_the_generated_library(self):
        header = ("---\natom_family: SPEC\ncontainer:\n  component: C200\n"
                  "context:\n  template: behavior_trait\nstate:\n  status: draft\n---\n"
                  "\n## Summary\n\nTrait\n\n## Claim\n\nKeep the outcome.\n")
        formal = self.drafts / "AN-S-1@1-draft-SPEC-BEHAVIOR_TRAIT--formal.md"
        prose = self.drafts / "AN-S-2@1-draft-SPEC-BEHAVIOR_TRAIT--prose.md"
        formal.write_text(header + "\n## Formal Claim\n\n```lean\n#guard true\n```\n")
        prose.write_text(header + "\n## Details\n\nUse the terminal result.\n")
        traits = behavior_traits.trait_sources(drafts=self.drafts)
        self.assertEqual(traits, {"BehaviorTraits/formal": "#guard true\n"})

    def test_rejects_unclosed_lean_block(self):
        self.policy("broken", "```lean\ndef value := true")
        with self.assertRaisesRegex(ValueError, "expected one closed, nonempty Lean block"):
            policy_sources(self.drafts)
