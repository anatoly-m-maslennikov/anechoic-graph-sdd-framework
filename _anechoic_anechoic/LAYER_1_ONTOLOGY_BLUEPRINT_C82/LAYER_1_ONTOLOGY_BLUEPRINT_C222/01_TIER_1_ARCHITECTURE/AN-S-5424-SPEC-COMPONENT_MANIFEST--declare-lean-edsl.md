---
atom_family: SPEC
atom_id: AN-S-5424
container:
  component: C222
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5424@1
state:
  status: active
  version: 2
  updated_at: '2026-12-15T12:46:42.914349+00:00'
---
## Summary

Declare Lean eDSL

## Purpose

Define the shared Lean declaration primitives.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C224',
    name='Lean eDSL',
    layer=1,
    viewpoint_whitelist=['SPEC'],
)
```
