---
atom_family: SPEC
atom_id: AN-S-2586
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-25T22:39:53.415909+00:00"
---
## Summary

Declare Projection.Updated At

## Claim

### Prose Claim

The Updated At value equals the maximum happened_at among Event Records whose single object_output has no version, has this Projection ID, and has action create or update.

### Formal Claim

```python
from datetime import datetime
from anechoic.formal_claims import declare_entity

declare_entity(
    entity_name='Updated At',
    relation_name="IS_PROPERTY_OF",
    base_path='Projection',
    property_occurrence_cardinality=1, value_format=datetime, value_cardinality=1, dependent_property_cardinality=0,
)
```

