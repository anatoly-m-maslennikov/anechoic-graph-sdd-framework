---
atom_family: SPEC
atom_id: AN-S-2190
container:
  component: C15
tier: 1
context:
  viewpoint: DES
state:
  status: active
  version: 6
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-2190@5
---

## Summary

Declare Schema Aspect

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import Aspect
declare_entity(entity_name='Schema', instance=Aspect(address='PROJECT STRUCTURE//ANECHOIC <+ Aspects <+ Engineering <+ Operation <+ Data Handling <+ Schema'))
```

## Semantics

The structure of derived records and their declared columns, formats and generation. A schema describes data structure. Data values and their files are separate from the schema.
