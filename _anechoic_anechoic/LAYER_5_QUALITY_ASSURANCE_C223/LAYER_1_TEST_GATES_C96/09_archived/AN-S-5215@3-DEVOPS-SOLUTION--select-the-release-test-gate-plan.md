---
atom_family: SPEC
atom_id: AN-S-5215
container:
  component: C96
tier: 0
context:
  template: solution
  viewpoint: DevOps
relations:
  ANSWERS:
  - AN-S-5213@5
  IS_REPLACEMENT_FOR:
  - AN-S-5215@2
state:
  status: archived
  version: 3
  updated_at: '2026-12-08T19:06:09.522727+00:00'
---

## Summary

Select the release test gate plan.

## Claim

### Prose Claim

Validate the settings before returning the ordered plan. Continue reads the plan
saved in the journal. Run suite modules through the Test Gate launcher and
write one report per run under the target Project. Invoke Studio canaries
through their CLI and record the returned evidence.

### Formal Claim

```python
component_workflow(
    component='C96',
    action='select_release_gate_plan',
    machine={
        'id': 'c96_select_release_gate_plan',
        'initial': 'validating',
        'states': {
            'validating': {'on': {
                'plan_selected': {'target': 'returning', 'guard': {
                    'type': 'matchesTrace', 'params': {
                        'kind': 'effect', 'target': 'gate_plan', 'outcome': 'selected',
                    },
                }},
                'settings_refused': {'target': 'refused', 'guard': {
                    'type': 'matchesTrace', 'params': {'kind': 'output', 'outcome': 'refused'},
                }},
            }},
            'returning': {'on': {
                'plan_returned': {'target': 'selected', 'guard': {
                    'type': 'matchesTrace', 'params': {'kind': 'output', 'outcome': 'selected'},
                }},
            }},
            'selected': {'type': 'final'},
            'refused': {'type': 'final'},
        },
    },
)
```
