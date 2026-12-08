---
atom_family: SPEC
atom_id: AN-S-2086
container:
  component: C16
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-27T15:07:37.342283+00:00"
---
## Summary

Declare SCHEDULERS

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ScopeUnit

declare_entity(
    entity_name='SCHEDULERS',
    instance=ScopeUnit(
        structural_level=4,
        id='CA-SU-32',
        name='SCHEDULERS',
        label='FEATURE_GROUP',
        ordered=False,
        container='TOOLS',
    ),
)
```

