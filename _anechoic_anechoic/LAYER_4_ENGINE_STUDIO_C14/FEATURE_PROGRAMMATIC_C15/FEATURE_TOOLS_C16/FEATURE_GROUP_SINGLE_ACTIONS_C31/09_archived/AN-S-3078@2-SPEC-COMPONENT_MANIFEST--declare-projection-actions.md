---
atom_family: SPEC
atom_id: AN-S-3078
container:
  component: C31
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:01.040939+00:00"
---

## Summary

Declare PROJECTION_ACTIONS

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C37',
        name='PROJECTION_ACTIONS',
        viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
    ),
)
```
