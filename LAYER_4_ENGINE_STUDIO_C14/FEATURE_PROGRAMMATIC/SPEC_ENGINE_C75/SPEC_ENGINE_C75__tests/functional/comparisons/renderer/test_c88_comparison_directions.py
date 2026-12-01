import copy
import os
import shutil
import unittest
from pathlib import Path

# fmt: off
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.\
    LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_2_SPEC_READING_C83.\
    _package__shared import load_boundary_model
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.\
    LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_2_SPEC_READING_C83.\
    SPECIFICATION_MODEL_C85._package__shared import outcome_cases
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.\
    LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_3_LEAN_TRANSLATOR_C84.\
    _package__shared import compile_lean
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.\
    LAYER_2_FORMAL_SPECIFICATION_C94.LAYER_4_SPEC_COMPARISON_C88.\
    _package__shared import compare_obligations, compare_trace_workflow
# fmt: on

_C94_SPECS = Path(
    "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/"
    "SPEC_ENGINE_C75/LAYER_2_FORMAL_SPECIFICATION_C94"
)
_SOURCES = (
    (
        "01_TIER_1_ARCHITECTURE/"
        "AN-S-4935-SPEC-COMPONENT_MANIFEST--declare-spec-comparison.md",
        "AN-S-4935",
        6,
        "C94",
        "bc119f2c0e4a0d7f6157058a9e4717078a94a68be49da87e2991c7bc81d06627",
    ),
    (
        "LAYER_4_SPEC_COMPARISON_C88/"
        "AN-S-5030-DES-SOLUTION--compare-formal-spec-obligations.md",
        "AN-S-5030",
        5,
        "C88",
        "1345e90e69245e3d379066819cf7e781def14972f50f7e0029401c2b62473d59",
    ),
)


class ComparisonDirectionTests(unittest.TestCase):
    def test_each_comparison_is_a_required_effect(self):
        lean = os.environ.get("ANECHOIC_TEST_LEAN") or shutil.which("lean")
        if not lean:
            self.skipTest("Lean unavailable")
        root = Path(__file__).resolve().parents[7]
        pins = []
        for relative, atom, version, component, digest in _SOURCES:
            path = _C94_SPECS / relative
            pins.append(
                {
                    "path": path.as_posix(),
                    "atom_id": atom,
                    "version": version,
                    "status": "active",
                    "container_component": component,
                    "sha256": digest,
                }
            )
        compiled = compile_lean(load_boundary_model(root, "C88", *pins))
        self.assertEqual(
            ["manifest", "contract", "solution"], compiled["compiled_roles"]
        )
        contract, workflow = (
            compiled["claims"]["contract"],
            compiled["claims"]["solution"],
        )
        targets = (
            "C88.manifest_contract",
            "C88.manifest_solution",
            "C88.contract_solution",
        )
        expected = {(target, "compared") for target in targets}
        cases, _ = outcome_cases(compiled["claims"]["manifest"]["boundaries"])
        self.assertEqual(expected, set(cases[0]["must_effect"]))
        self.assertEqual(expected, set(contract["must_effect"]))
        self.assertEqual(
            "matched",
            compare_trace_workflow(contract, workflow, lean=lean)["status"],
        )
        self._assert_public_comparison(pins, contract, lean)
        self._assert_required_effects(contract, workflow, targets, lean)

    def _assert_required_effects(self, contract, workflow, targets, lean):
        for target in targets:
            with self.subTest(target=target):
                mutant = copy.deepcopy(workflow)
                for state in mutant["states"]:
                    for transition in state["transitions"]:
                        if transition["expect"].get("target") == target:
                            transition["expect"]["target"] = "missing"
                report = compare_trace_workflow(contract, mutant, lean=lean)
                self.assertEqual("conflicting", report["status"])
                self.assertTrue(
                    any(
                        f["key"] == "must_effect"
                        and f["left"][0] == target
                        and f["status"] == "conflicting"
                        for f in report["facts"]
                    )
                )

    def _assert_public_comparison(self, pins, contract, lean):
        sources = {
            "manifest": pins[0],
            "contract": pins[0],
            "solution": pins[1],
        }
        obligations = {
            "manifest": {"z": 1, "m": 8, "a": 2},
            "contract": {"z": 1, "a": 2},
            "solution": {"z": 3, "a": 2},
        }
        report = compare_obligations(sources, obligations, lean=lean)
        directions = [
            target.removeprefix("C88.")
            for target, _ in contract["must_effect"]
        ]
        self.assertEqual(directions, list(report["directions"]))

        def fact(key, left, right, status):
            return {"key": key, "left": left, "right": right, "status": status}

        a = fact("a", 2, 2, "matched")
        m = fact("m", 8, None, "unresolved")
        z_equal = fact("z", 1, 1, "matched")
        z_conflict = fact("z", 1, 3, "conflicting")
        expected = {
            "manifest_contract": {
                "status": "unresolved",
                "facts": [a, m, z_equal],
            },
            "manifest_solution": {
                "status": "conflicting",
                "facts": [a, m, z_conflict],
            },
            "contract_solution": {
                "status": "conflicting",
                "facts": [a, z_conflict],
            },
        }
        self.assertEqual(
            {
                "sources": sources,
                "status": "conflicting",
                "directions": expected,
            },
            report,
        )
