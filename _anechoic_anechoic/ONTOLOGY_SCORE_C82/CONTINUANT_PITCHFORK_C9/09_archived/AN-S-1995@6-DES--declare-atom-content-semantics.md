---
atom_family: SPEC
atom_id: AN-S-1995
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 6
  updated_at: "2026-11-25T22:54:39.074922+00:00"
---
## Summary

Declare Atom.Content.Semantics

## Claim

### Formal Claim

```python
from anechoic.formal_claims import Cardinality, declare_entity
from anechoic.model import Delivery, Evaluation, Method, Requirement

declare_entity(
    entity_name='Semantics',
    relation_name='IS_PROPERTY_OF',
    base_path='Atom.Content',
    value_cardinality=Cardinality(minimum=0, maximum=1),
    dependent_property_cardinality=0,
    applies_to_entity_classes=(Requirement, Method, Evaluation, Delivery),
)
```

