---
atom_family: SPEC
atom_id: AN-S-2023
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-25T22:46:52.500757+00:00"
---
## Summary

Declare Projection.Source.Atoms

## Claim

### Prose Claim



Each value is an Atom ID with an explicit Version.
### Formal Claim

```python
# model
from anechoic.formal_claims import Cardinality, declare_entity

declare_entity(
    entity_name='Atoms',
    relation_name='IS_PROPERTY_OF',
    base_path='Projection.Source',
    property_occurrence_cardinality=Cardinality(minimum=0, maximum=1),
    value_cardinality=Cardinality(minimum=0, maximum=None),
    value_format='str',
    dependent_property_cardinality=0,
)
```

