---
atom_family: SPEC
atom_id: AN-S-5426
container:
  component: C222
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 1
  updated_at: '2026-12-10T17:13:15.096791+00:00'
---
## Summary

Declare Anechoic Project Model

## Purpose

Define Model and Manifest forms for Project ontology declarations using the abstract kinds.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C226',
    name='Anechoic Project Model',
    layer=3,
    viewpoint_whitelist=['SPEC'],
)
```
