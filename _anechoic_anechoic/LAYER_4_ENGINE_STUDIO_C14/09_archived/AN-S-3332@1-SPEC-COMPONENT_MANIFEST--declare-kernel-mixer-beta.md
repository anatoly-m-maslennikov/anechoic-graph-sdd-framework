---
atom_family: SPEC
atom_id: AN-S-3332
container:
  component: C14
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 1
  updated_at: '2026-11-22T11:16:25.636571+00:00'
---
## Summary

Declare Kernel Mixer Beta

## Purpose

Contain Beta's Database Server and the read-only Model and Structure Hosts.

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C67',
        name='Kernel Mixer Beta',
        viewpoint_whitelist=['DES', 'SPEC'],
        boundaries={},
    ),
)
```
