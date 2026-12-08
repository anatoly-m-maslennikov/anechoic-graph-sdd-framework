---
atom_family: SPEC
atom_id: AN-S-3079
container:
  component: C31
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 6
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare PROJECT_ACTIONS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C39',
    name='PROJECT_ACTIONS',
    viewpoint_whitelist=[],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-open'}}
```
