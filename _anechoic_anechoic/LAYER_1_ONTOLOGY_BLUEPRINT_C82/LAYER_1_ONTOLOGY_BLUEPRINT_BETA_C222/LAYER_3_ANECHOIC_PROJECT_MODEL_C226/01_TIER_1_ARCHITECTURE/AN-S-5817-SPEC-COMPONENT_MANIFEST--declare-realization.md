---
atom_family: SPEC
atom_id: AN-S-5817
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

Declare Realization

## Purpose

Declare implementation Packages, Modules, Units, and Git and GitHub artifacts.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C231',
    name='Realization',
    viewpoint_whitelist=['SPEC'],
)
```
