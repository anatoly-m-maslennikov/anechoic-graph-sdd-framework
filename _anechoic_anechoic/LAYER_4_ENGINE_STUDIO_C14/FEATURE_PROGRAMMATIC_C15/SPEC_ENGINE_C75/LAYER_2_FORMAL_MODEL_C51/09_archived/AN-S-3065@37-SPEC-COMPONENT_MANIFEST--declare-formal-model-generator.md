---
atom_family: SPEC
atom_id: AN-S-3065
container:
  component: C51
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 37
  updated_at: "2026-11-26T15:52:29.789815+00:00"
---

## Summary

Declare FORMAL_MODEL_GENERATOR

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C50',
    name='FORMAL_MODEL_GENERATOR',
    viewpoint_whitelist=['DES', 'QA', 'SPEC', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'imports': ['manifest_compiler_CS1__shared.bounded_run',
                      'manifest_compiler_CS1__shared.previous_claims',
                      'manifest_compiler_CS1__shared.stage_model',
                      'manifest_compiler_CS1__shared.compile_ingested_cli',
                      'manifest_compiler_CS1__shared.read_active_model_sources',
                      'manifest_compiler_CS1__shared.render_atom_header_lean',
                      'manifest_compiler_CS1__shared.verify_model_lean',
                      'manifest_compiler_CS1__shared.write_model',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._check_manifest_property_bearers',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._check_relation_references',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._class_property_aliases',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._merge_constraint_claims',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._native_claim',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._native_claim_text',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.admit_active_model_records',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.assemble_model_classes',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.assemble_model_modules',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.build_model_class_source',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.compile_native_bindings',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.load_compiled_model',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.load_native_model',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.model_module_name',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.native_manifest_model',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.reviewed_model_records',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.select_model_claims',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.select_model_declarations',
                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                      'model_field_validation.validate_model_fields',
                      'FEATURE_MODEL_VALIDATION__shared.bind_model_declarations',
                      'FEATURE_MODEL_VALIDATION__shared.BoundNativeModel',
                      'FEATURE_MODEL_VALIDATION__shared.validate_model_instance',
                      'ADAPTERS_C30__shared.read_current_model_carriers',
                      'FEATURE_TOOLS__shared.atomic_write',
                      'FEATURE_TOOLS__shared.resolve_project',
                      'relation_declaration_catalog__pub.build_relation_declaration_catalog',
                      'ADAPTERS_C30__shared.CEILINGS',
                      'ADAPTERS_C30__shared.ReadContext',
                      'ADAPTERS_C30__shared.open_regular',
                      'FEATURE_TOOLS__shared.resolve_native_project',
                      'atom_reference__pub.derive_atom_ref',
                      'cardinality__pub.cardinality_bounds',
                      'ADAPTERS_C30__shared.matches_named_value',
                      'carrier_read__pub.parse_carrier',
                      'code_access_rules__pub.parse_code_access',
                      'component_manifest__pub.parse_component_manifest_fields',
                      'dataclass_field_contract__pub.validate_field_contracts',
                      'FEATURE_FORMAL_MODEL_ENGINE.FEATURE_FORMAL_MODEL_ENGINE__shared.resolve_model_claim_reference',
                      'ADAPTERS_C30__shared.parse_content',
                      'ADAPTERS_C30__shared.canonical_model_address',
                      'ADAPTERS_C30__shared.model_class_target',
                      'ADAPTERS_C30__shared.model_declaration_subject',
                      'ADAPTERS_C30__shared.simple_model_address',
                      'FEATURE_MODEL_VALIDATION__shared.open_admitted_model',
                      'FEATURE_MODEL_VALIDATION__shared.open_serialized_model',
                      'FEATURE_MODEL_VALIDATION__shared.verify_model',
                      'ADAPTERS_C30__shared.native_header_view',
                      'ADAPTERS_C30__shared.canonical_native_header',
                      'ADAPTERS_C30__shared.CUSTOM_MODEL_DIRECTORY',
                      'ADAPTERS_C30__shared.PROJECT_CONFIG_DIRECTORY',
                      'ADAPTERS_C30__shared.NativeModelClaimError',
                      'ADAPTERS_C30__shared.parse_native_model_claim',
                      'FEATURE_FORMAL_MODEL_ENGINE.FEATURE_FORMAL_MODEL_ENGINE__shared.lint_native_model_claim',
                      'component_seed_manifest__pub.read_component_seed_manifest',
                      'ADAPTERS_C30__shared.active_manifest_carriers',
                      'ADAPTERS_C30__shared.select_manifest_carriers',
                      'ADAPTERS_C30__shared.manifest_inputs',
                      'ADAPTERS_C30__shared.manifest_state_fields',
                      'ADAPTERS_C30__shared.order_properties',
                      'ADAPTERS_C30__shared.Span',
                      'ADAPTERS_C30__shared.Name',
                      'ADAPTERS_C30__shared.ValueLiteral',
                      'ADAPTERS_C30__shared.FormatReference',
                      'ADAPTERS_C30__shared.Cardinality',
                      'ADAPTERS_C30__shared.Qualification',
                      'ADAPTERS_C30__shared.DeclaredReference',
                      'ADAPTERS_C30__shared.SelectionGroup',
                      'ADAPTERS_C30__shared.SelectionSuffix',
                      'ADAPTERS_C30__shared.PathStep',
                      'ADAPTERS_C30__shared.Path',
                      'ADAPTERS_C30__shared.RelationLink',
                      'ADAPTERS_C30__shared.RelationChain',
                      'ADAPTERS_C30__shared.ParsedSubject',
                      'ADAPTERS_C30__shared.parse_subject_expression',
                      'ADAPTERS_C30__shared.render_subject',
                      'ADAPTERS_C30__shared.GrammarSource',
                      'ADAPTERS_C30__shared.GrammarPin',
                      'ADAPTERS_C30__shared.InitialAtomSelector',
                      'ADAPTERS_C30__shared.SubjectNotationError',
                      'ADAPTERS_C30__shared.SubjectProfile',
                      'ADAPTERS_C30__shared.get_profile',
                      'ADAPTERS_C30__shared.namespace_local_expression',
                      'ADAPTERS_C30__shared.parse_initial_atom_selector',
                      'ADAPTERS_C30__shared.parse_subject',
                      'ADAPTERS_C30__shared.profile_evidence'],
          'exports': {'FEATURE_FORMAL_MODEL_GENERATOR__shared._add_unambiguous_addresses': {'private': ['CS1']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._check_manifest_property_bearers': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._check_relation_references': {'private': ['CS1']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._class_property_aliases': {'private': ['CS1',
                                                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._merge_constraint_claims': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._native_claim': {'private': ['CS1']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared._native_claim_text': {'private': ['CS1']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.admit_active_model_records': {'private': ['CS1',
                                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/manifest_compiler_CS1__tests/functional']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.assemble_model_classes': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.assemble_model_modules': {'private': ['CS1',
                                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.build_model_class_source': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.compile_native_bindings': {'private': ['CS1',
                                                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/manifest_compiler_CS1__tests/functional']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.load_compiled_model': {'private': ['CS1']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.load_native_model': {'private': ['C75', 'CS1',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.model_module_name': {'private': ['CS1']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.native_manifest_model': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.reviewed_model_records': {'private': ['CS1',
                                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/manifest_compiler_CS1__tests/functional']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.select_model_claims': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']},
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.select_model_declarations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/FEATURE_FORMAL_MODEL_GENERATOR__tests']}}},
 'io': {'server': {'standalone_model_generate': {'transport': 'cli',
                                                 'runner': 'managed_python',
                                                 'module': 'LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.generate_model',
                                                 'arguments': ['--project-root',
                                                               '<project-root>',
                                                               '--output',
                                                               '<python-file>']},
                   'image_model_stage': {'transport': 'cli',
                                         'runner': 'managed_python',
                                         'module': 'LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.image_model_stage',
                                         'arguments': ['<project-root>',
                                                       '<control-root>',
                                                       '<timeout-seconds>',
                                                       '[<previous-image-id>]']},
                   'image_model_compile': {'transport': 'cli',
                                           'runner': 'managed_python',
                                           'module': 'LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.image_model_compile'}},
        'client': [{'component': 'C45',
                    'interface': 'previous_image_model_claim_selection'}]},
 'state': {'reads': ['active Project, Component and Component Seed '
                     'manifests',
                     'admitted Model claims',
                     'previous-image claim selection'],
           'writes': ['generated Model package and metadata',
                      'private Model staging files']}}
```

## Component Contract

### Compile a Project Structure snapshot against an admitted Model

#### Guarantee

Given a selected Project Manifest and an admitted Model, return a
serializable Structure snapshot. Include the Project Manifest reference
and digest, the Component ownership and source pins, and each admitted
Component Seed's owner and Manifest reference.

Reject invalid Component identity or containment, duplicate Component
paths, and inputs that change during compilation.

For image staging, admit a supplied previous image only after its Model
Claim selection matches the staged Claims. Reject an unavailable previous
image or changes to the staged source inventory.

#### References

AN-S-3065, AN-S-3089, and AN-T-2947.
