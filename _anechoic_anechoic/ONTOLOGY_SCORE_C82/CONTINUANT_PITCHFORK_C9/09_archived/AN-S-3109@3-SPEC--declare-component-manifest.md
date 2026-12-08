---
atom_family: SPEC
atom_id: AN-S-3109
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
state:
  status: "archived"
  version: 3
  updated_at: '2026-11-20T14:42:07.157939+00:00'
---

## Summary

Declare Component Manifest

## Claim scope

MODEL//ANECHOIC <+ Node//Artifact//Atom//Spec Atom//Manifest//Component Manifest

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import Manifest

class ComponentManifest(Manifest):
    pass

declare_entity(
    entity_name='Component Manifest',
    entity_class=ComponentManifest,
    entity_kind='Primary',
)
```
