---
atom_family: SPEC
atom_id: AN-S-3071
container:
  component: C16
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 5
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare SINGLE_ACTIONS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C31',
    name='SINGLE_ACTIONS',
    viewpoint_whitelist=['DES', 'SPEC', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-open'}}
```
