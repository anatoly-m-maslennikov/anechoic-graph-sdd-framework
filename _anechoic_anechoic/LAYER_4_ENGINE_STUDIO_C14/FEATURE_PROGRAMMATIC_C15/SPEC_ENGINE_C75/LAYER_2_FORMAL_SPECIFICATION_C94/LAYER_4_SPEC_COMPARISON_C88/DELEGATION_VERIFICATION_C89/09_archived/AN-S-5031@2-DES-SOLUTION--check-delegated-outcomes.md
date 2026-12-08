---
atom_family: SPEC
atom_id: AN-S-5031
container:
  component: C89
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  ANSWERS: [AN-S-4936@2]
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-27T16:43:06.703447+00:00"
---

## Summary

Check delegated outcomes

## Claim

Load the selected parent effect and pinned child Specs, check the child relationship, compare the declared and modeled outcome, and report the result. For a sibling, check the declared relationship and client interface against the selected event, provider Manifest, and any explicit provider bindings. Compare through C88.compare_delegation and report the result.

### Formal Claim

```python
component_workflow(
    component='C89',
    action='check_child_outcome',
    machine={'id': 'check_child_outcome',
 'initial': 'idle',
 'states': {'idle': {'on': {'request': {'to': 'step0', 'expect': {'kind': 'trigger'}}}},
            'step0': {'on': {'effect0': {'to': 'step1',
                                         'expect': {'kind': 'effect',
                                                    'target': 'C89.child_outcome_comparison',
                                                    'outcome': 'reported'}}}},
            'step1': {'on': {'return': {'to': 'done',
                                        'expect': {'kind': 'output',
                                                   'outcome': 'compared'}}}},
            'done': {'type': 'final'}}},
)
```

```python
component_workflow(
    component='C89',
    action='check_sibling_outcome',
    machine={
        'id': 'check_sibling_outcome', 'initial': 'admit',
        'states': {
            'admit': {'on': {
                'declared_sibling': {'to': 'compare', 'expect': {
                    'kind': 'effect', 'target': 'C89.sibling_request',
                    'outcome': 'observed',
                    'detail': {'siblings': True, 'client_declared': True}}},
                'non_sibling': {'to': 'reject_parent', 'expect': {
                    'kind': 'effect', 'target': 'C89.sibling_request',
                    'outcome': 'observed', 'detail': {'siblings': False}}},
                'undeclared_client': {'to': 'reject_client', 'expect': {
                    'kind': 'effect', 'target': 'C89.sibling_request',
                    'outcome': 'observed',
                    'detail': {'siblings': True, 'client_declared': False}}},
            }},
            'compare': {'on': {'report': {'to': 'reported', 'expect': {
                'kind': 'effect', 'target': 'C89.sibling_outcome_comparison',
                'outcome': 'reported'}}}},
            'reported': {'on': {'return': {'to': 'end', 'expect': {
                'kind': 'output', 'outcome': 'compared'}}}},
            'reject_parent': {'on': {'raise': {'to': 'parent_error', 'expect': {
                'kind': 'effect', 'target': 'C89.sibling_admission_error',
                'outcome': 'raised', 'detail': {'exception': 'ValueError'}}}}},
            'parent_error': {'on': {'return_error': {'to': 'end', 'expect': {
                'kind': 'output', 'outcome': 'rejected_non_sibling'}}}},
            'reject_client': {'on': {'raise': {'to': 'client_error', 'expect': {
                'kind': 'effect', 'target': 'C89.sibling_admission_error',
                'outcome': 'raised', 'detail': {'exception': 'ValueError'}}}}},
            'client_error': {'on': {'return_error': {'to': 'end', 'expect': {
                'kind': 'output', 'outcome': 'rejected_undeclared_client'}}}},
            'end': {'type': 'final'},
        },
    },
)
```
