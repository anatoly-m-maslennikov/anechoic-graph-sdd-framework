---
atom_family: SPEC
atom_id: AN-S-5816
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

Declare Project Structure

## Purpose

Declare Components, API Endpoints, and references that bind Components to formal Specs.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C230',
    name='Project Structure',
    viewpoint_whitelist=['SPEC'],
)
```
