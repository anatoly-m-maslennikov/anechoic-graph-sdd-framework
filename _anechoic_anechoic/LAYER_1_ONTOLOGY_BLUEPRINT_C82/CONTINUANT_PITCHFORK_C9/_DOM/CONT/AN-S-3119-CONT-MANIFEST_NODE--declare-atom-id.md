---
atom_family: SPEC
atom_id: AN-S-3119
concern:
  subject: Atom ID
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom.Header
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 8
  updated_at: '2026-11-28T19:42:40.433917+00:00'
---

## Summary

Declare Atom ID

## Formal Manifest

```python anechoic-edsl
from anechoic.model import Atom

property(
    name="Atom ID",
    bearer=Atom.Header,
    property_occurrence_cardinality=1,
    value_cardinality=1,
    value_format=str,
)
```

## Semantics

The Atom keeps this ID throughout its lifecycle.
