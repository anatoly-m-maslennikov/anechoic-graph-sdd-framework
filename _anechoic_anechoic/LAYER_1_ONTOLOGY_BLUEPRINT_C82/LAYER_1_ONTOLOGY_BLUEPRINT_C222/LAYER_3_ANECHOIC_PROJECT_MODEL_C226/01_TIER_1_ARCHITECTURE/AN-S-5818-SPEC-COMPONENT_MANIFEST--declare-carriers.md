---
atom_family: SPEC
atom_id: AN-S-5818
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

Declare Carriers

## Purpose

Declare files, folders, file formats, and database carriers.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C232',
    name='Carriers',
    viewpoint_whitelist=['SPEC'],
)
```
