"""Test native binding and legacy discovery."""

from datetime import date
from pathlib import Path
from unittest.mock import NonCallableMock
import sys


sys.path.insert(0, str((TOOLS := Path(__file__).resolve().parents[1]).parent))
sys.path.insert(0, str(TOOLS))

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.FEATURE_PROJECT_TOOLS__tests \
    .FEATURE_PROJECT_TOOLS__tests__shared import (  # noqa: E402  # fmt: skip
    validate_manifest,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared \
    import (  # noqa: E402  # fmt: skip
    legacy_settings_to_manifest,
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import ProjectSelectionError  # fmt: skip
# fmt: on


def _manifest_result(**fields):
    mock = NonCallableMock(spec_set=["name", *fields], **fields)
    mock.name = "Anechoic"
    return mock


class SelectionCases2:
    def test_passes_the_authored_lens_whitelist_to_typed_validation(self):
        for lenses in ([], ["SPEC"]):
            with self.subTest(lenses=lenses):
                self.carrier(lens_whitelist=lenses)

                def check(fields, component_id):
                    manifest = validate_manifest(fields, component_id)
                    self.assertEqual(lenses, manifest.lens_whitelist)
                    return manifest

                resolve_native_project(
                    self.root, self.native.name, validate_manifest=check
                )

    def test_binds_validated_parameters_and_accepts_identity_only_validator(
        self,
    ):
        self.carrier(
            parameters={
                "paths": {"control_root": ".anechoic_anechoic"},
                "values": [1, False],
            }
        )
        validated = {"effective": {"list": [1, False]}}

        def check(fields, component_id):
            self.assertEqual([1, False], fields["parameters"]["values"])
            validate_manifest(fields, component_id)
            return _manifest_result(prefix="AN", parameters=validated)

        selected = resolve_native_project(
            self.root, self.native.name, validate_manifest=check
        )
        validated["effective"]["list"].append(2)
        expected = {"effective": {"list": [1, False]}}
        self.assertEqual(expected, selected.parameters)
        legacy = resolve_native_project(
            self.root,
            self.native.name,
            validate_manifest=lambda fields, component: _manifest_result(
                prefix="AN"
            ),
        )
        self.assertEqual(
            {
                "paths": {"control_root": ".anechoic_anechoic"},
                "values": [1, False],
            },
            legacy.parameters,
        )
        with self.assertRaisesRegex(
            ProjectSelectionError, "parameters must be a mapping"
        ):
            resolve_native_project(
                self.root,
                self.native.name,
                validate_manifest=lambda fields, component: _manifest_result(
                    prefix="AN", parameters=None
                ),
            )

    def test_root_prefix_and_legacy_control_root_bind_selection(self):
        for spelling, prefix in (
            (".anechoic_anechoic", "dot"),
            ("_anechoic_anechoic", "underscore"),
        ):
            with self.subTest(spelling=spelling):
                target = self.root / spelling
                if self.native != target:
                    self.native.rename(target)
                    self.native = target
                for parameters in (
                    {},
                    {"project": {"root": {"prefix": prefix}}},
                    {"paths": {"control_root": spelling}},
                ):
                    self.carrier(parameters=parameters)
                    self.assertEqual(target, self.select().control_root)
                for parameters in (
                    {
                        "project": {
                            "root": {
                                "prefix": "dot"
                                if prefix == "underscore"
                                else "underscore"
                            }
                        }
                    },
                    {"project": {"root": {"prefix": "invalid"}}},
                    {"paths": {"control_root": "wrong"}},
                ):
                    self.carrier(parameters=parameters)
                    with self.assertRaises(ProjectSelectionError):
                        self.select()

    def test_settings_conversion_preserves_all_other_values_through_selection(
        self,
    ):
        settings = {
            "schema_version": "2.0",
            "projection": {"version": 2},
            "artifact_timestamps": {"timezone": "local"},
            "artifacts": {
                "identity": {"project_prefix": "AN", "ceiling": 999},
                "types": ["a", "b"],
            },
            "authority": {"tiers": {"ordered": ["core", "standard"]}},
            "authority_modes": {"project": "strict"},
            "git": {"required": True},
            "governance_surfaces": {"scope_hub": False},
            "paths": {"control_root": ".anechoic_anechoic"},
            "project": {"name": "Anechoic", "key": "anechoic"},
            "project_mcp": {"http_port": 56317, "ratio": 0.5},
        }
        runtime = {
            "project_mcp": {
                "startup_timeout_seconds": 90,
                "build_if_missing": True,
            },
            "workbench": {"schema_mode": "native", "result_ttl_seconds": 300},
        }
        converted = legacy_settings_to_manifest(
            settings, runtime_settings=runtime
        )
        self.carrier(**converted)
        selected = self.select()
        self.assertEqual(runtime, selected.parameters["runtime"])
        restored = converted["parameters"]
        del restored["runtime"]
        restored["project"]["name"] = selected.project_name
        restored["artifacts"]["identity"]["project_prefix"] = (
            selected.project_prefix
        )
        self.assertEqual(settings, restored)
        self.assertNotIn("name", selected.parameters["project"])
        self.assertIs(
            type(selected.parameters["project_mcp"]["http_port"]), int
        )
        self.assertIs(type(selected.parameters["git"]["required"]), bool)
        self.assertIs(type(selected.parameters["artifacts"]["types"]), list)

    def test_settings_conversion_refuses_unrepresentable_or_invalid_input(
        self,
    ):
        base = {
            "project": {"name": "Anechoic"},
            "artifacts": {"identity": {"project_prefix": "AN"}},
        }
        for extra, message in (
            ({"date": date(2026, 1, 1)}, "settings.date"),
            ({"float": float("nan")}, "settings.float"),
            ({"bad": {1: "value"}}, "non-string key"),
            ({str(i): i for i in range(17)}, "parameter limit"),
        ):
            with (
                self.subTest(extra=extra),
                self.assertRaisesRegex(ValueError, message),
            ):
                legacy_settings_to_manifest({**base, **extra})
        with self.assertRaisesRegex(ValueError, "already contain a runtime"):
            legacy_settings_to_manifest(
                {**base, "runtime": {}}, runtime_settings={}
            )
        with self.assertRaisesRegex(ValueError, "runtime.workbench.expiry"):
            legacy_settings_to_manifest(
                base,
                runtime_settings={"workbench": {"expiry": date(2026, 1, 1)}},
            )
        for change in (
            {"project": {"name": " Anechoic"}},
            {"artifacts": {"identity": {"project_prefix": "an"}}},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                legacy_settings_to_manifest({**base, **change})

    def test_refuses_contradictory_identity_and_invalid_owner(self):
        for values, error in (
            ({"name": "other"}, "name contradicts"),
            ({"prefix": "XX"}, "prefix contradicts"),
            ({"tier": 0}, "Invalid Active"),
            ({"component": "C43"}, "invalid, or unsafe"),
        ):
            with (
                self.subTest(values=values),
                self.assertRaisesRegex(ProjectSelectionError, error),
            ):
                self.carrier(**values)
                self.select()

    def test_refuses_symlink_manifest(self):
        outside = self.carrier()
        renamed = outside.rename(self.root / "outside.md")
        outside.symlink_to(renamed)
        with self.assertRaisesRegex(
            ProjectSelectionError, "invalid, or unsafe"
        ):
            self.select()
