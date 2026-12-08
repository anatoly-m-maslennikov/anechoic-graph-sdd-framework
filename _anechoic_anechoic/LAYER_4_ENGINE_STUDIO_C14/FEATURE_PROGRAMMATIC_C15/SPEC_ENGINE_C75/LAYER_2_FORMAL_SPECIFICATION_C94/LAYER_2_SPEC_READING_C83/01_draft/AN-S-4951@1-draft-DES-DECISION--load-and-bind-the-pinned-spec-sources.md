---
atom_family: SPEC
atom_id: AN-S-4951
container:
  component: C83
tier: 1
context:
  template: DECISION
  viewpoint: DES
relations:
  IS_SOLUTION_FOR:
  - AN-S-4950@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-11-26T00:00:00Z'
---

## Summary

Load and bind the pinned Spec sources.

## Approach

Read each exact source pin. Check the Manifest and carrier roles, Component IDs, and required links. Collect unsupported claim issues before returning the bound sources.

## Claim

### Formal Claim

```python
component_workflow(
    component='C83',
    action='load_boundary_model',
    machine={
        'id': 'c83_load_boundary_model',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'requested': {'target': 'working', 'guard': {'type': 'matchesTrace',
                    'params': {'kind': 'trigger'}}},
            }},
            'working': {'on': {
                'effect_recorded': {'target': 'returning', 'guard': {'type': 'matchesTrace',
                    'params': {'kind': 'effect', 'target': 'C83.pinned_sources', 'outcome': 'loaded'}}},
            }},
            'returning': {'on': {
                'result_returned': {'target': 'done', 'guard': {'type': 'matchesTrace',
                    'params': {'kind': 'output', 'outcome': 'loaded'}}},
            }},
            'done': {'type': 'final'},
        },
    },
)
```
