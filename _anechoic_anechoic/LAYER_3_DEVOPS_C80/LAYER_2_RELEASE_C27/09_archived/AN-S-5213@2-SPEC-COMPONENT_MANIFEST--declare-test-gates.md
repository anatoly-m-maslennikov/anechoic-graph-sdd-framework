---
atom_family: SPEC
atom_id: AN-S-5213
container:
  component: C27
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: '2026-11-29T15:49:58.147897+00:00'
---

## Summary

Declare Test Gates

## Purpose

Select the test suites that gate Local Release. Record one switch per
Studio suite in `test_gates.toml`. Pin the selected gates and Functional
mode at Start so Continue reuses the same plan. Construct calls to the
Studio Test Suite CLI.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C96',
    name='Test Gates',
    layer=1,
    viewpoint_whitelist=['DevOps'],
)
```

## Component Boundaries

```python
{'code': {'exports': {
    'LAYER_1_TEST_GATES_C96__shared.GATE_NAMES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
    'LAYER_1_TEST_GATES_C96__shared.HOST_GATES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
    'LAYER_1_TEST_GATES_C96__shared.IMAGE_GATES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
    'LAYER_1_TEST_GATES_C96__shared.gate_plan': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
    'LAYER_1_TEST_GATES_C96__shared.load_gate_plan': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
    'LAYER_1_TEST_GATES_C96__shared.valid_gate_plan': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
    'LAYER_1_TEST_GATES_C96__shared.gate_command': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment']},
    'LAYER_1_TEST_GATES_C96__shared.SUITE': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment']},
}}}
```

## Component Contract

Return one ordered plan for the configured switches and Functional mode.
Refuse a missing, extra, or non-Boolean gate switch.

```python trace
declare_trace_contract(
    action='select_release_gate_plan',
    cases={
        'selected': {'must_effect': (('gate_plan', 'selected'),)},
        'refused': {'forbid_effect': ('gate_plan',)},
    },
)
```
