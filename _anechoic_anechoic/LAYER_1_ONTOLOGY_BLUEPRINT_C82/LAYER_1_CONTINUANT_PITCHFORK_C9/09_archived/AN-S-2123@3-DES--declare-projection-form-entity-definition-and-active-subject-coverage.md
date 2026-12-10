---
atom_family: SPEC
atom_id: AN-S-2123
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-25T22:43:37.766412+00:00"
---
## Summary

Declare Projection/(.Form := Entity Definition and Active Subject Coverage)

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import Projection

class EntityDefinitionAndActiveSubjectCoverage(Projection):
    pass

declare_entity(entity_class=EntityDefinitionAndActiveSubjectCoverage, entity_name='Entity Definition and Active Subject Coverage', qualification_property_path="Projection.Form")
```
