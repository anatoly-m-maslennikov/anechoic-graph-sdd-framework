---
atom_family: SPEC
atom_id: AN-S-4955
container:
  component: C85
tier: 1
context:
  template: DECISION
  viewpoint: DES
relations:
  IS_SOLUTION_FOR:
  - AN-S-4954@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-11-26T00:00:00Z'
---

## Summary

Normalize the pinned formal declarations.

## Approach

Validate the Manifest. Parse each supported claim for its carrier role and Component. Collect normalized declarations and source-linked issues or unresolved findings.

## Claim

### Formal Claim

```python
component_workflow(
    component='C85',
    action='normalize_spec',
    machine={
        'id': 'c85_normalize_spec',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'requested': {'target': 'working', 'guard': {'type': 'matchesTrace',
                    'params': {'kind': 'trigger'}}},
            }},
            'working': {'on': {
                'effect_recorded': {'target': 'returning', 'guard': {'type': 'matchesTrace',
                    'params': {'kind': 'effect', 'target': 'C85.formal_declarations', 'outcome': 'normalized',
                               'detail': {'model': 'request_normalized_model'}}}},
            }},
            'returning': {'on': {
                'result_returned': {'target': 'done', 'guard': {'type': 'matchesTrace',
                    'params': {'kind': 'output', 'outcome': 'normalized'}}},
            }},
            'done': {'type': 'final'},
        },
    },
)
```
