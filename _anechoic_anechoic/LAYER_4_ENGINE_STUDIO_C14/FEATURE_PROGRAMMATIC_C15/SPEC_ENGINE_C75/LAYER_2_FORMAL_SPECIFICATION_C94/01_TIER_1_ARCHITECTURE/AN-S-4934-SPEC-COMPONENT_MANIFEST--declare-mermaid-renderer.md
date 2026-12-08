---
atom_family: SPEC
atom_id: AN-S-4934
container:
  component: C94
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4934@3
state:
  status: active
  version: 5
  updated_at: '2026-12-01T08:05:03.046508+00:00'
---
## Summary

Declare Mermaid Renderer

## Purpose

Render a Mermaid Solution diagram from the normalized formal model.

## Component Identity

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(component_id='C87', layer=3, name='Mermaid Renderer', viewpoint_whitelist=['DES', 'SPEC']),
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-closed', 'exports': {'_package__shared.framing_to_mermaid': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional/comparisons/framing']},
                      '_package__shared.group_to_mermaid': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional/integration']},
                      '_package__shared.render_solution': {'shared': ['C75',
                                                                      'C88',
                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_SPECIFICATION_C94/LAYER_4_SPEC_COMPARISON_C88/group_comparison', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional/comparisons', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional/workflows/manifest', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional/workflows/trace_values',
                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/formal_operations',
                                                                     ]},
                      '_package__shared.render_workflow_diagram': {'shared': ['C75',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/SPEC_ENGINE_C75__tests/functional/workflows/trace_values',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/formal_operations',
                                                                             ]}}},
 'io': {'server': {'render_solution': {'outcomes': {'rendered': {'must_effect': [('C87.mermaid_diagram',
                                                                                  'rendered',
                                                                                  {'model': 'request_normalized_model'})]}}}}}}
```

## Component Contract

Render a Mermaid diagram for the admitted Solution claim from the normalized formal model. The diagram represents the selected supported claim form.


```python trace
declare_trace_contract(
    action='render_solution',
    output='rendered',
    must_effect=(('C87.mermaid_diagram', 'rendered', {'model': 'request_normalized_model'}),),
)
```