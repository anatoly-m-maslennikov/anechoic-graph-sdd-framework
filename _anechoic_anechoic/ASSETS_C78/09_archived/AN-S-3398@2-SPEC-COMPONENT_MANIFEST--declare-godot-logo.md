---
atom_family: SPEC
atom_id: AN-S-3398
container:
  component: C78
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 2
  updated_at: '2026-11-23T09:15:54.889519+00:00'
---

## Summary

Declare Godot Logo

## Purpose

Maintain the editable Godot scene and source assets for the Anechoic logo.

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C77',
        name='Godot Logo',
        viewpoint_whitelist=['DES', 'SPEC'],
    ),
)
```
