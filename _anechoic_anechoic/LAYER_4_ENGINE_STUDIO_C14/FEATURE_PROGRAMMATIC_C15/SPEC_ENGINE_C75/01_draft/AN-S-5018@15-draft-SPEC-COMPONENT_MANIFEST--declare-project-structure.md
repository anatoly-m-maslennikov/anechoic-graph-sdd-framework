---
atom_family: SPEC
atom_id: AN-S-5018
container:
  component: C75
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5018@14
state:
  status: draft
  version: 15
  updated_at: '2026-12-03T05:48:23+00:00'
---
## Summary

Declare Project Structure

## Purpose

Compile the Project's Component and Seed Structure against an admitted Model.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C93',
    name='PROJECT_STRUCTURE',
    layer=2,
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-closed',
    'exports': {'LAYER_2_PROJECT_STRUCTURE_C93__manifests.component_formal_input': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests']},
                      'LAYER_2_PROJECT_STRUCTURE_C93__manifests.apply_component_destinations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests']},
                      'LAYER_2_PROJECT_STRUCTURE_C93__runtime.runtime_call_denial': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests']},
                'LAYER_2_PROJECT_STRUCTURE_C93__shared.audit_runtime_calls': {'shared': ['C75']},
                'LAYER_2_PROJECT_STRUCTURE_C93__shared._validation_fields': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests']},
                'LAYER_2_PROJECT_STRUCTURE_C93__rows.StructureAdmissionError': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests',
                                                                                           'C75']},
                'LAYER_2_PROJECT_STRUCTURE_C93__shared.compile_structure': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests',
                                                                                       'C75', 'C19']},
                'LAYER_2_PROJECT_STRUCTURE_C93__rows.formal_structure_inputs': {'private': ['C75']},
                'LAYER_2_PROJECT_STRUCTURE_C93__rows.compile_structure_rows': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_PROJECT_STRUCTURE_C93__tests',
                                                                                          'C75']}},
    'imports': [
                'LAYER_2_PROJECT_STRUCTURE_C93__runtime.runtime_call_denial',
                'PROJECT_SUPPORT.PROJECT_SELECTION.PROJECT_SELECTION__shared.resolve_native_project',
                'carriers.content.atom_reference__pub.COMPONENT_MANIFEST_FILENAME',
                'carriers.header.header__shared.spec_folder_layout',
                'model.model_capture.model_inputs',
                'settings.project.project__shared.manifest_purpose',
                'settings.project.project_manifest__pub.manifest_summary_fields',
                'sources.inventory.source_row__pub.json_value',
                'structure.components.component_manifest__pub.component_contract_fences',
                'structure.components.component_manifest__pub.parse_component_manifest',
                'structure.viewpoint_scopes__pub.compile_viewpoint_groups',
                'structure.viewpoint_scopes__pub.validate_viewpoint_whitelist',
        'LAYER_2_PROJECT_STRUCTURE_C93__shared._validation_fields',
        'LAYER_2_PROJECT_STRUCTURE_C93__shared.compile_structure',
        'LAYER_2_PROJECT_STRUCTURE_C93__rows.StructureAdmissionError',
        'LAYER_2_PROJECT_STRUCTURE_C93__rows.compile_structure_rows',
        'model_capture.model_inputs',
        'ADAPTERS_C30__shared.CEILINGS', 'ADAPTERS_C30__shared.CarrierError',
        'ADAPTERS_C30__shared.LimitReached', 'ADAPTERS_C30__shared.ReadContext',
        'ADAPTERS_C30__shared.open_regular', 'ADAPTERS_C30__shared.native_header_view',
        'ADAPTERS_C30__shared.spec_folder_layout', 'ADAPTERS_C30__shared.select_manifest_carriers',
        'ADAPTERS_C30__shared.manifest_inputs', 'ADAPTERS_C30__shared.manifest_state_fields',
        'ADAPTERS_C30__shared.manifest_purpose',
        'component_manifest__pub.parse_component_manifest', 'code_access_rules__pub.parse_code_access',
        'viewpoint_scopes__pub.compile_viewpoint_groups', 'viewpoint_scopes__pub.validate_viewpoint_whitelist',
        'atom_reference__pub.derive_atom_ref', 'atom_reference__pub.COMPONENT_MANIFEST_FILENAME',
        'carrier_read__pub.parse_carrier',
        'project_manifest__pub.manifest_summary_fields',
        'component_seed_manifest__pub.read_component_seed_manifest',
        'source_row__pub.json_value',
                'settings.selection.selection__shared.resolve_native_project',
    ],
}, 'io': {'server': {'compile_project_structure': {
    'transport': 'in_process', 'entry': 'LAYER_2_PROJECT_STRUCTURE_C93__shared.compile_structure',
}, 'compile_pinned_structure': {
    'transport': 'in_process', 'entry': 'LAYER_2_PROJECT_STRUCTURE_C93__rows.compile_structure_rows',
}, 'audit_runtime_calls': {
    'transport': 'in_process', 'entry': 'LAYER_2_PROJECT_STRUCTURE_C93__runtime.audit_runtime_calls',
}}}, 'state': {'reads': ['admitted Model', 'pinned Structure rows',
                         'active Project, Component, and Component Seed Manifests'], 'writes': []}}
```

## Component Contract

### Compile Project Structure against an admitted Model

#### Guarantee

Return Project Structure bound to the supplied Model fingerprint and Project Manifest digest. Include Component ownership, source pins, authored Component purposes, and Seed owners and fields.

Reject invalid identity or containment, duplicate Component IDs or paths, and Structure inputs that change during compilation.

```python trace
declare_trace_contract(
    action='compile_project_structure',
    cases={
        'succeeded': {'must_effect': (('C93.structure_snapshot', 'ready'),)},
        'failed': {'forbid_effect': ('C93.structure_snapshot',)},
    },
)
```

### Compile from a staged snapshot

Consume the supplied snapshot rows and selected Manifest pin. Validate
containment against the supplied Model. Return the Structure with its
Model fingerprint, Project Manifest digest, and carrier pins. The Model
fingerprint must be the same at `requested`, the ready effect, and `returned`.

For this action, `carrier_pins` maps each selected Component and Seed
Manifest's Project-relative source path to its SHA-256 digest. At
`requested`, derive the map from the staged rows selected by the Model
and containment. At the ready effect and `returned`, derive it from
`components` and `packages`. Resolve their paths from the control root.

A comparison requires independent evidence of the input selection and
a complete observation at each step. Report missing evidence as unresolved.

```python trace
declare_trace_contract(action='compile_pinned_structure', interface='compile_pinned_structure',
    transport='in_process', cases={
        'succeeded': {
            'must_effect': (('C93.structure_snapshot', 'ready'),),
            'same_values': (
                (('requested', 'model_sha256'), ('C93.structure_snapshot', 'model_sha256')),
                (('C93.structure_snapshot', 'model_sha256'), ('returned', 'model_sha256')),
                (('requested', 'carrier_pins'), ('C93.structure_snapshot', 'carrier_pins')),
                (('C93.structure_snapshot', 'carrier_pins'), ('returned', 'carrier_pins')),
            ),
            'value_types': {('requested', 'carrier_pins'): 'object'},
        },
        'failed': {'forbid_effect': ('C93.structure_snapshot',)},
})
```