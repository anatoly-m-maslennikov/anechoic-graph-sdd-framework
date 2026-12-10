---
atom_family: SPEC
atom_id: AN-S-3164
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_property
state:
  status: "archived"
  version: 4
  updated_at: "2026-11-25T22:11:22.382823+00:00"
---

## Summary

Declare Subject

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, Property
from anechoic.formal_claims import Cardinality

class Property3164(Property):
    name = 'Subject'
    bearer = Atom.Header.Concern
    field_options = {'default': None, 'kw_only': True}
    property.cardinality = Cardinality(minimum=0, maximum=1)
    property.value.cardinality = 1
    property.value.format = str | None
```
