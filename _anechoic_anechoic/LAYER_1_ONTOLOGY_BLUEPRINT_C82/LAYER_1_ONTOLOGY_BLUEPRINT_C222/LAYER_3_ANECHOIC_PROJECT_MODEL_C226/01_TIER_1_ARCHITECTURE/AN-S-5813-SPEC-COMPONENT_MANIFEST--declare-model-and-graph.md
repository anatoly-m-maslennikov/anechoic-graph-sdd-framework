---
atom_family: SPEC
atom_id: AN-S-5813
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

Declare Model and Graph

## Purpose

Declare the Model and Graph roots and how a Project selects its effective Model.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C227',
    name='Model and Graph',
    viewpoint_whitelist=['SPEC'],
)
```
