---
atom_family: SPEC
atom_id: AN-S-5821
container:
  component: C226
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 1
  updated_at: '2026-12-10T21:36:23.393549+00:00'
---
## Summary

Declare Constraints, Workflows, and Lifecycle

## Purpose

Declare shared Constraint, Workflow, and Lifecycle forms and revision transition rules.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C235',
    name='Constraints, Workflows, and Lifecycle',
    viewpoint_whitelist=['SPEC'],
)
```
