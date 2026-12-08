---
atom_family: SPEC
atom_id: AN-S-3379
container:
  component: C62
tier: 0
context:
  template: solution
  viewpoint: SPEC
relations:
  ANSWERS:
  - AN-S-3088@28
  IS_REPLACEMENT_FOR:
  - AN-S-3379@4
state:
  status: active
  version: 5
  updated_at: '2026-12-01T13:02:40.088262+00:00'
---

## Summary

Build and host the initial Model and Structure for a selected Project.

## Claim

### Prose Claim

In the Backend Runtime, Manifest Runtime requests a build, opens the
admitted Model, and publishes its
matching Structure, and yields both to its caller.

### Formal Claim

```python
component_workflow(
    component='C62',
    action='manifest_runtime_start',
    machine={
        'id': 'c62_manifest_runtime_start',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'runtime_opened': {'target': 'step_1', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger'}}},
            }},
            'step_1': {'on': {
                'request_model_build': {'target': 'step_2', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C66'}}},
            }},
            'step_2': {'on': {
                'verify_model_and_publish_structure': {'target': 'step_3', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C62'}}},
            }},
            'step_3': {'on': {
                'yield_admitted_artifacts': {'target': 'succeeded', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'succeeded'}}},
            }},
            'succeeded': {'type': 'final'},
        },
    },
)
```

## Details

Use AN-S-2686 for trace evidence.
