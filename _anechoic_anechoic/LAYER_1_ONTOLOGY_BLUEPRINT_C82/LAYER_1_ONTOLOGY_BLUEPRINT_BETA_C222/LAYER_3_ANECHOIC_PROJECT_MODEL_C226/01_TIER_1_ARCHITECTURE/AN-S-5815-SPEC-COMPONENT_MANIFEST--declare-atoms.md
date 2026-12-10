---
atom_family: SPEC
atom_id: AN-S-5815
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

Declare Atoms

## Purpose

Declare Atom families, Header and Content properties, revision identity, and Atom-specific constraints.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C229',
    name='Atoms',
    viewpoint_whitelist=['SPEC'],
)
```
