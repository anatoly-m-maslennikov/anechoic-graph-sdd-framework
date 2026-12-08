---
atom_family: SPEC
atom_id: AN-S-3054
container:
  component: C75
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3054@11
  - AN-S-3054@10
state:
  status: active
  version: 12
  updated_at: '2026-12-02T10:11:06.856947+00:00'
---
## Summary

Declare Formal Model

## Purpose

Group Model compilation, bundled Model classes, and validation.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C51',
    name='FORMAL_MODEL',
    layer=2,
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'io': {'server': {}}, 'code': {'peer_access': 'peer-closed', 'imports': ['access.code_access.allows_import',
                                                                             'assembly.model_class_assembly.assemble_model_classes',
                                                                             'assembly.model_class_assembly.assemble_model_modules',
                                                                             'assembly.model_class_assembly.build_model_class_source',
                                                                             'FEATURE_MODEL_VALIDATION__shared.validate_model_instance',
                                                                             'model_field_validation.validate_model_fields',
                                                                             'FEATURE_FORMAL_MODEL_ENGINE.native_model_lint__pub',
                                                                             'FEATURE_FORMAL_MODEL_GENERATOR__shared.select_model_declarations',
                                                                             'FEATURE_MODEL_VALIDATION__shared.bind_model_declarations',
                                                                             'model_constraint_claims._constraint_owners',
                                                                             'manifest_property_fields._index_classes',
                                                                             'native.native_manifest_model.load_native_model',
                                                                             'native.native_manifest_model',
                                                                             'structure.structure__shared.CodeAccessOwnership',
                                                                             'structure.code_access_rules__pub.parse_code_access',
                                                                             'access.code_access_check.check_code_access',
                                                                             'structure.code_access_rules__pub.module_visibility',
                                                                             'FEATURE_MODEL_VALIDATION__shared.validate_model_fields',
                                                                             'FEATURE_GENERATED_MODEL_C52__shared.AtomDestination',
                                                                             'FEATURE_GENERATED_MODEL_C52__shared.AtomDestinationFile',
                                                                             'model_rules.model_population_validation.validate_population_uniqueness',
                                                                             'model_rules.model_relation_endpoints.validate_relation_endpoint_levels',
                                                                             'model_declaration_bindings._MIGRATED_RUNTIME_NAMES',
                                                                             'model_rules.model_ordering_bindings.derive_declared_sibling_links',
                                                                             'model_rules.model_ordering_bindings.validate_declared_sibling_order',
                                                                             'admission.reviewed_instance_check.ViewpointValidationContext',
                                                                             'admission.reviewed_instance_check.bind_reviewed_instance_check',
                                                                         ], 'exports': {}}}
```

## Component Contract

### Formal model responsibilities

#### Guarantee

C50 compiles the pinned Model declarations. C52 provides the bundled
Model classes. C53 verifies the admitted Model and validates instances
against it. Each child declares its own boundaries.

```python group
declare_group_contract(
    roles={'generation': 'C50', 'classes': 'C52', 'validation': 'C53'},
    entry_points=(),
)
```