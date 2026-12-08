---
atom_family: SPEC
atom_id: AN-S-3065
container:
  component: C51
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-22T02:28:07.993873+00:00"
---

## Summary

Declare FORMAL_MODEL_GENERATOR

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C50',
        name='FORMAL_MODEL_GENERATOR',
        viewpoint_whitelist=['DES', 'QA', 'SWD'],
    ),
)
```
