---
atom_family: SPEC
atom_id: AN-S-3053
container:
  component: C15
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:00.915435+00:00"
---

## Summary

Declare CONNECTOR_TOOLS

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C17',
        name='CONNECTOR_TOOLS',
        viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
    ),
)
```
