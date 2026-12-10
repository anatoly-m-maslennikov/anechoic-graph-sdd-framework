---
atom_family: SPEC
atom_id: AN-S-2606
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
state:
  status: "archived"
  version: 11
  updated_at: '2026-11-20T14:42:07.157939+00:00'
---

## Summary

Declare Node

## Claim scope

MODEL//ANECHOIC <+ Node

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity

class Node:
    pass

declare_entity(
    entity_name='Node',
    entity_class=Node,
    entity_kind='Primary',
)
```
