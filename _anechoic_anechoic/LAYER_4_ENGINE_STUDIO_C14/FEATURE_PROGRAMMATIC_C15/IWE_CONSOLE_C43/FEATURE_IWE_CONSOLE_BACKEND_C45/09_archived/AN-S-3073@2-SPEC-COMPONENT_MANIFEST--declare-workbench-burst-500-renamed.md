---
atom_family: SPEC
atom_id: AN-S-3073
container:
  component: C45
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:00.893155+00:00"
---

## Summary

Declare WORKBENCH_BURST_500_RENAMED

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C910647071',
        name='WORKBENCH_BURST_500_RENAMED',
        viewpoint_whitelist=['DES'],
    ),
)
```
