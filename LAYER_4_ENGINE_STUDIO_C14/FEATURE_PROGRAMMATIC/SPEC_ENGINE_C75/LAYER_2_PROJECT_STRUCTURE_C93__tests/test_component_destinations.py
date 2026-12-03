"""Check the declared destination without changing the observed directory."""

from unittest import TestCase
from ..LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__manifests import (
    apply_component_destinations,
)


class ComponentDestinationsTests(TestCase):
    def test_intended_component_destination_is_explicit_and_preserves_the_observation(
        self,
    ):
        components = {
            "C14": {
                "spec_directory": "OLD_C14",
                "fields": {"name": "Unrelated"},
            }
        }
        apply_component_destinations({}, components)
        assert "intended_spec_directory" not in components["C14"]
        apply_component_destinations(
            {"component_destinations": {"C14": "parent_C01/NEW_C14"}},
            components,
        )
        assert components["C14"]["spec_directory"] == "OLD_C14"
        assert (
            components["C14"]["intended_spec_directory"]
            == "parent_C01/NEW_C14"
        )
        for invalid in (
            "../NEW_C14",
            "BAD_C15",
            "/NEW_C14",
            "parent//NEW_C14",
        ):
            with self.assertRaisesRegex(
                ValueError, "Invalid intended destination"
            ):
                apply_component_destinations(
                    {"component_destinations": {"C14": invalid}}, components
                )
