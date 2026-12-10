---
atom_family: SPEC
atom_id: AN-S-3137
concern:
  subject: Layer
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Manifest//Component
    Manifest
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  viewpoint: DOM/CONT
state:
  status: draft
  version: 5
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare Layer

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import ComponentManifest, Property

class Property3137(Property):
    name = 'Layer'
    bearer = ComponentManifest
    field_options = {'default': None}
    property.value.format = int | None
```

## Semantics

A Component at L0 is a Feature. An omitted Layer defaults to L0.
A declared Layer is a non-negative integer. Compare layer numbers
within one sibling group.
