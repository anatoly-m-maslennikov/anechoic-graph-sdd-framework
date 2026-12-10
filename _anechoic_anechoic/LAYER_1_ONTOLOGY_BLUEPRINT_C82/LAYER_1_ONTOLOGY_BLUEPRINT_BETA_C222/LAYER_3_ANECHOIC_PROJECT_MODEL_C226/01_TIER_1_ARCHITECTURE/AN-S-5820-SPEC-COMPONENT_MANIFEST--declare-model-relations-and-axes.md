---
atom_family: SPEC
atom_id: AN-S-5820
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

Declare Model Relations and Axes

## Purpose

Declare the Model's Relation catalog and concrete Axes.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C234',
    name='Model Relations and Axes',
    viewpoint_whitelist=['SPEC'],
)
```
