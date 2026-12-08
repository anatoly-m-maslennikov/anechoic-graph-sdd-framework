---
atom_family: SPEC
atom_id: AN-S-3066
container:
  component: C51
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 12
  updated_at: '2026-11-30T19:45:37.427828+00:00'
---
## Summary

Declare GENERATED_MODEL

## Purpose

Supply the bundled Model classes to admitted consumers.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(component_id='C52', name='GENERATED_MODEL', viewpoint_whitelist=['DES'])
```

## Component Boundaries

```python
{'io': {'class_shapes': {'Atom': {'fields': {'header': 'AtomHeader',
                                             'content': 'AtomContent'}},
                         'Plan': {'base': 'Atom'}}},
 'code': {'exports': {'FEATURE_GENERATED_MODEL_C52__shared.Atom': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_GENERATED_MODEL_C52/FEATURE_GENERATED_MODEL_C52__tests']},
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomContent': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_GENERATED_MODEL_C52/FEATURE_GENERATED_MODEL_C52__tests']},
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomContext': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_GENERATED_MODEL_C52/FEATURE_GENERATED_MODEL_C52__tests']},
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomDestination': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/FEATURE_MODEL_VALIDATION__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/FEATURE_MODEL_VALIDATION__tests/code_access', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/FEATURE_MODEL_VALIDATION__tests/model_rules']},
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomDestinationFile': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/FEATURE_MODEL_VALIDATION__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/FEATURE_MODEL_VALIDATION__tests/code_access', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/FEATURE_MODEL_VALIDATION__tests/model_rules']},
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomHeader': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_GENERATED_MODEL_C52/FEATURE_GENERATED_MODEL_C52__tests']},
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomTier': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_GENERATED_MODEL_C52/FEATURE_GENERATED_MODEL_C52__tests']},
                      'FEATURE_GENERATED_MODEL_C52__shared.Plan': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests/declarations', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_GENERATED_MODEL_C52/FEATURE_GENERATED_MODEL_C52__tests',
                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/test_support/legacy_candidate_schema']},
                      'FEATURE_GENERATED_MODEL_C52__shared.PlanForm': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests/declarations',
                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/test_support/legacy_candidate_schema']},
                      'FEATURE_GENERATED_MODEL_C52__shared.WorkReport': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_TOOLS__tests/declarations',
                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/test_support/legacy_candidate_schema']}},
          'imports': ['FEATURE_GENERATED_MODEL_C52__shared.Atom',
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomContent',
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomContext',
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomHeader',
                      'FEATURE_GENERATED_MODEL_C52__shared.AtomTier',
                      'FEATURE_GENERATED_MODEL_C52__shared.Plan']}}
```

## Component Contract

```python shape
declare_shape_contract(
    record='Atom',
    fields={'header': 'AtomHeader', 'content': 'AtomContent'},
    subtype='Plan',
)
```