---
atom_family: SPEC
atom_id: AN-S-3070
container:
  component: C16
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-26T15:52:29.516351+00:00"
---

## Summary

Declare SCHEDULERS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C32',
    name='SCHEDULERS',
    viewpoint_whitelist=['DES', 'SPEC', 'SWD'],
)
```
