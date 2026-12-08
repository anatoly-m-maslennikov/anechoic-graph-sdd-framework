---
atom_family: SPEC
atom_id: AN-S-5018
container:
  component: C75
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 4
  updated_at: '2026-11-26T23:49:21Z'
---

## Summary

Declare Project Structure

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
{'code': {
    'imports': [
        'ADAPTERS_C30__shared.CEILINGS', 'ADAPTERS_C30__shared.CarrierError',
        'ADAPTERS_C30__shared.LimitReached', 'ADAPTERS_C30__shared.ReadContext',
        'ADAPTERS_C30__shared.open_regular', 'ADAPTERS_C30__shared.native_header_view',
        'ADAPTERS_C30__shared.spec_folder_layout', 'ADAPTERS_C30__shared.select_manifest_carriers',
        'ADAPTERS_C30__shared.manifest_inputs', 'ADAPTERS_C30__shared.manifest_state_fields',
        'component_manifest__pub.parse_component_manifest', 'code_access_rules__pub.parse_code_access',
        'viewpoint_scopes__pub.compile_viewpoint_groups', 'viewpoint_scopes__pub.validate_viewpoint_whitelist',
        'atom_reference__pub.derive_atom_ref', 'carrier_read__pub.parse_carrier',
        'project_manifest__pub.manifest_summary_fields',
        'component_seed_manifest__pub.read_component_seed_manifest',
    ],
    'exports': {'LAYER_2_PROJECT_STRUCTURE_C93__shared.compile_structure': {'shared': ['C75']},
                'LAYER_2_PROJECT_STRUCTURE_C93__rows.compile_structure_rows': {'shared': ['C75']}},
}, 'io': {'server': {'compile_project_structure': {
    'transport': 'in_process', 'entry': 'LAYER_2_PROJECT_STRUCTURE_C93__shared.compile_structure',
}}}, 'state': {'reads': ['active Project, Component, and Component Seed Manifests'], 'writes': []}}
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
        'succeeded': {
            'must_effect': (('C93.structure_snapshot', 'ready'),),
            'same_values': ((('source', 'component_purpose'), ('snapshot', 'component_purpose')),
                            (('source', 'seed_purpose'), ('snapshot', 'seed_purpose'))),
        },
        'failed': {'forbid_effect': ('C93.structure_snapshot',)},
    },
)
```
