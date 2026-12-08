---
atom_family: SPEC
atom_id: AN-S-3078
container:
  component: C31
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 4
  updated_at: "2026-11-26T15:52:29.686903+00:00"
---

## Summary

Declare PROJECTION_ACTIONS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C37',
    name='PROJECTION_ACTIONS',
    viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
)
```
