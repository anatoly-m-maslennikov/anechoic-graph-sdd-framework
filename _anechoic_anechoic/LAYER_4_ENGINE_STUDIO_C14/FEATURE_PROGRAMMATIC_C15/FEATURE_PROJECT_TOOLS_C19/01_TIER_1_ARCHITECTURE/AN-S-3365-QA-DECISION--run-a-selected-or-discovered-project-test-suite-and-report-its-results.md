---
atom_family: SPEC
atom_id: AN-S-3365
container:
  component: C19
tier: 1
context:
  template: DECISION
  viewpoint: QA
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3365@6
  IS_SOLUTION_FOR:
  - AN-S-3287@8
state:
  status: active
  version: 7
  updated_at: '2026-12-03T21:36:27+00:00'
---

## Summary

Run a selected or discovered Project Test Suite and report its results.

## Claim

### Prose Claim

The suite validates its request and discovers or selects test modules. It runs the modules in fresh interpreters and returns their results and a status.

### Formal Claim

```python
component_workflow(
    component='C19',
    action='run_project_test_suite',
    machine={
        'id': 'c19_run_project_test_suite',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'suite_requested': {'target': 'selecting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger'}}},
            }},
            'selecting': {'on': {
                'run_selected_tests': {'target': 'running', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C19'}}},
                'invalid_selection_or_environment': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'running': {'on': {
                'suite_passed': {'target': 'succeeded', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'succeeded'}}},
                'suite_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'succeeded': {'type': 'final'},
            'failed': {'type': 'final'},
        },
    },
)
```

## Details

Use AN-S-2686 for trace evidence.
