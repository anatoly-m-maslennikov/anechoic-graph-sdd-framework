---
atom_family: SPEC
atom_id: AN-S-3040
container:
  component: C00
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 1
  updated_at: '2026-11-19T00:00:00Z'
---

## Summary

Declare Meta-ontology

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C9',
        name='Meta-ontology',
        layer=1,
        viewpoint_whitelist=['DES', 'DES/DOM', 'DevOps', 'QA', 'SWD'],
    ),
)
```
