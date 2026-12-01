---
atom_family: SPEC
atom_id: AN-S-3163
concern:
  subject: Concern
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom.Header
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  lens: DOM/CONT
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3163@6
state:
  status: "active"
  version: 7
  updated_at: '2026-12-01T17:43:50+00:00'
---

## Summary

Declare Concern

## Claim

### Prose Claim

A Concern locator records a Subject with its Path and Relation. Supply all three together. Continuant Declarations require one Concern. SPEC and Project Config use one locator. Tickets use an optional list of locators. AN-S-5255 defines the Carrier encoding.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, Property
from anechoic.formal_claims import Cardinality

class Property3163(Property):
    name = 'Concern'
    bearer = Atom.Header
    property.dependent_property.name.allowed = ('Subject', 'Path', 'Relation')
    property.dependent_property.ordered_pairs = (('Subject', 'Path'), ('Path', 'Relation'))
    property.cardinality = Cardinality(minimum=0, maximum=1)
    property.value.cardinality = 0
    property.value.format = object
```
