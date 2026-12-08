"""Evaluation is separate from parsing and uses exact reviewed code."""

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass
from hashlib import sha256
import unittest


from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.admission.reviewed_instance_check import (
    ViewpointValidationContext,
    bind_reviewed_instance_check,
)


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class ScopeUnit:
    structural_level: int
    container: "ScopeUnit | None" = None


CLAIM = (
    "from anechoic.formal_claims import declare_entity\n"
    "from anechoic.model import ScopeUnit\n"
    "\n"
    "def check_structural_level(unit: ScopeUnit) -> bool:\n"
    "    expected = 0 if unit.container is None else "
    "unit.container.structural_level + 1\n"
    "    return unit.structural_level == expected\n"
    "\n"
    'declare_entity(entity_name="structural_level", '
    'relation_name="IS_PROPERTY_OF",\n'
    '               base_path="Scope Unit", '
    "instance_check=check_structural_level)\n"
)


class ReviewedInstanceCheckTests(unittest.TestCase):
    def bind(self, claim=CLAIM, *, reviewed_claim=CLAIM, model_types=None):
        if model_types is None:
            model_types = {"ScopeUnit": ScopeUnit}
        return bind_reviewed_instance_check(
            claim,
            reference="CA-R-2554",
            reviewed_claim_sha256=sha256(reviewed_claim.encode()).hexdigest(),
            model_types=model_types,
        )

    def test_evaluates_root_and_contained_instances(self):
        validate = self.bind()
        root = ScopeUnit(0)
        self.assertTrue(validate(root))
        self.assertTrue(validate(ScopeUnit(1, root)))
        self.assertFalse(validate(ScopeUnit(1)))
        self.assertFalse(validate(ScopeUnit(3, root)))
        with self.assertRaisesRegex(TypeError, "requires ScopeUnit"):
            validate({"structural_level": 0})

    def test_rejects_unreviewed_source_and_unbound_type(self):
        with self.assertRaisesRegex(
            ValueError, "differs from the reviewed source"
        ):
            self.bind(CLAIM.replace("expected", "changed"))
        with self.assertRaisesRegex(ValueError, "unbound Model type"):
            self.bind(model_types={})

    def test_requires_a_boolean_result(self):
        claim = CLAIM.replace(
            "return unit.structural_level == expected", "return 1"
        )
        validate = self.bind(claim, reviewed_claim=claim)
        with self.assertRaisesRegex(TypeError, "must return bool"):
            validate(ScopeUnit(0))

    def test_contextual_check_uses_a_read_only_viewpoint_catalog(self):
        claim = (
            CLAIM.replace(
                "import declare_entity",
                "import declare_entity, ViewpointValidationContext",
            )
            .replace(
                "unit: ScopeUnit",
                "unit: ScopeUnit, context: ViewpointValidationContext",
            )
            .replace(
                "unit.structural_level == expected",
                "unit.structural_level == expected and 'SWD' in context.viewpoint_paths",
            )
        )
        validate = self.bind(claim, reviewed_claim=claim)
        paths, groups = {"SWD"}, {"SWE": {"SWD"}}
        context = ViewpointValidationContext(paths, groups)
        paths.clear()
        groups["SWE"].clear()
        self.assertTrue(validate(ScopeUnit(0), context))
        self.assertEqual(context.viewpoint_groups["SWE"], {"SWD"})
        self.assertFalse(validate(ScopeUnit(0), ViewpointValidationContext((), {})))
        with self.assertRaisesRegex(
            TypeError, "requires ViewpointValidationContext"
        ):
            validate(ScopeUnit(0))

    def test_contextual_check_requires_the_declared_context_type(self):
        claim = CLAIM.replace(
            "unit: ScopeUnit", "unit: ScopeUnit, context: int"
        )
        with self.assertRaisesRegex(
            ValueError, "must be ViewpointValidationContext"
        ):
            self.bind(claim, reviewed_claim=claim)
        claim = claim.replace("context: int", "context: ViewpointValidationContext")
        with self.assertRaisesRegex(ValueError, "must be imported"):
            self.bind(claim, reviewed_claim=claim)
