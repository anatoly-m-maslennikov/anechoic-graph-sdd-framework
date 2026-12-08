---
atom_family: SPEC
atom_id: AN-S-4937
container:
  component: C94
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4937@6
state:
  status: active
  version: 7
  updated_at: '2026-12-01T08:05:07.169279+00:00'
---
## Summary

Declare Diagnostics

## Purpose

Format source-linked gaps and unresolved findings as diagnostics.

## Component Identity

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C90',
        layer=1,
        name='Diagnostics',
        viewpoint_whitelist=['DES', 'SPEC'],
    ),
)
```

## Component Boundaries

```python
{
            'code': {'peer_access': 'peer-closed', 'exports': {
                '_package__shared.finding': {'shared': ['C75', 'C85', 'C86', 'C88', 'C89',
                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/formal_operations',
                                                       ]},
                '_package__shared.verdict': {'shared': ['C86', 'C88', 'C89', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_SPECIFICATION_C94/LAYER_4_SPEC_COMPARISON_C88/trace_facts_impl']},
            }},
            'io': {'server': {'finding': {'outcomes': {
                'reported': {'must_effect': [('C90.source_diagnostic', 'formed')]},
            }}}},
        }
```

## Component Contract

Form a diagnostic from the source, field, and message of a finding.

Aggregate a list of comparison status strings. For the input observation,
`has_conflict` means the list contains `conflicting`.
`unresolved_or_empty` means the list is empty or contains `unresolved`.

```python trace
declare_trace_contract(
    action='finding',
    output='reported',
    must_effect=(('C90.source_diagnostic', 'formed'),),
    same_values=(
        (('requested', 'source'), ('result_returned', 'source')),
        (('requested', 'field'), ('result_returned', 'field')),
        (('requested', 'message'), ('result_returned', 'message')),
    ),
)
```

```python trace
declare_trace_contract(
    action='verdict',
    cases={
        'conflicting': {'must_effect': ((
            'C90.verdict_input', 'observed',
            {'has_conflict': True},
        ),)},
        'unresolved': {'must_effect': ((
            'C90.verdict_input', 'observed',
            {'has_conflict': False, 'unresolved_or_empty': True},
        ),)},
        'matched': {'must_effect': ((
            'C90.verdict_input', 'observed',
            {'has_conflict': False, 'unresolved_or_empty': False},
        ),)},
    },
)
```