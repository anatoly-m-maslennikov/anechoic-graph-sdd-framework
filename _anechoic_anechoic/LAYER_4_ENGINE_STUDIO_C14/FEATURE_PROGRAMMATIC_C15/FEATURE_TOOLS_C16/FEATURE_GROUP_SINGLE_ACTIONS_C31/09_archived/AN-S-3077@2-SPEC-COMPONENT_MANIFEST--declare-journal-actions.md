---
atom_family: SPEC
atom_id: AN-S-3077
container:
  component: C31
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:01.034990+00:00"
---

## Summary

Declare JOURNAL_ACTIONS

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C38',
        name='JOURNAL_ACTIONS',
        viewpoint_whitelist=[],
    ),
)
```
