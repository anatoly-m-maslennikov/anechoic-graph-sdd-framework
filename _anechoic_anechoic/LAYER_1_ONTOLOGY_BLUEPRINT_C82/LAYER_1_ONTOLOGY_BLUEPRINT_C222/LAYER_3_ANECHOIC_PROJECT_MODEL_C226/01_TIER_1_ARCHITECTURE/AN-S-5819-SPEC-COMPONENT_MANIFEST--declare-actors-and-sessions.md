---
atom_family: SPEC
atom_id: AN-S-5819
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

Declare Actors and Sessions

## Purpose

Declare Actors, Session Context, and Event Records.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C233',
    name='Actors and Sessions',
    viewpoint_whitelist=['SPEC'],
)
```
