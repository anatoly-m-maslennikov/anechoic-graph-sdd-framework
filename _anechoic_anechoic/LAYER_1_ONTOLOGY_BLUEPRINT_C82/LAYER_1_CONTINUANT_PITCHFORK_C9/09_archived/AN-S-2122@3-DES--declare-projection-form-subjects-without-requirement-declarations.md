---
atom_family: SPEC
atom_id: AN-S-2122
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-25T22:43:37.161844+00:00"
---
## Summary

Declare Projection/(.Form := Subjects without Requirement Declarations)

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import Projection

class SubjectsWithoutRequirementDeclarations(Projection):
    pass

declare_entity(entity_class=SubjectsWithoutRequirementDeclarations, entity_name='Subjects without Requirement Declarations', qualification_property_path="Projection.Form")
```
