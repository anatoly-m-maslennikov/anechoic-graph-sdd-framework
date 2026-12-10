---
atom_family: SPEC
atom_id: AN-S-3145
concern:
  subject: Boundaries
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Manifest//Component
    Seed Manifest
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  viewpoint: DOM/CONT
state:
  status: draft
  version: 7
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare Boundaries

## Semantics

Use the Component Manifest Boundary semantics for this mapping. A
Component Seed inherits its owning Component's rank and peer access.
It uses its owning Component's Runtime or names its host Runtime
Component in `process.host`. Its Code Access entries still govern
its imports and exports. Optional `state` and `io` describe its
owned state and interfaces within that Runtime boundary.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import ComponentSeedManifest, Property

class Property3145(Property):
    name = 'Boundaries'
    bearer = ComponentSeedManifest
    field_options = {'default': None}
    property.value.format = dict[str, object] | None
```
