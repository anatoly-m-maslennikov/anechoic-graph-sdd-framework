---
atom_family: SPEC
atom_id: AN-S-3096
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: '2026-11-20T14:42:07.157939+00:00'
---

## Summary

Declare Ephemeral

## Claim scope

MODEL//ANECHOIC <+ Node//Ephemeral

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import Node

class Ephemeral(Node):
    pass

declare_entity(
    entity_name='Ephemeral',
    entity_class=Ephemeral,
    entity_kind='Primary',
)
```
