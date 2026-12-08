---
atom_family: SPEC
atom_id: AN-S-3138
concern:
  subject: Boundaries
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Manifest
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 7
  updated_at: "2026-12-01T00:05:05.156572+00:00"
---

## Summary

Declare Boundaries

## Semantics

The `boundaries` value can contain optional `code`, `process`,
`state` and `io` sections. Keep Code Access import grants and export
visibility in `code`. Keep served and used interfaces in `io`.

`code.peer_access` defaults to `peer-open`. A peer-open caller at
rank N can import from sibling ranks at or below N. A peer-closed
caller can import from lower sibling ranks only. Imports must also
satisfy the caller's grants and the provider's visibility.

Apply rank at the first pair of divergent siblings in the ownership
paths. Descendants inherit the boundary of the sibling branch that
contains them. Imports within a Component follow its Package rules.

`process.runtime: True` declares a Runtime Component independently
of its code layer. Supply its launch interfaces in `entry_points`.
A Component can use the nearest containing Runtime or declare a
Runtime Component ID in `process.host`. This assignment governs
execution and import isolation. Containment governs ownership.

Implementation imports between distinct Runtime owners are forbidden.
Each Runtime may use its own client generated from shared interface
schemas. Call contracts declare which operations a Runtime can use.

`process.layer` is the call rank of a Runtime Component, with default
L0. `process.peer_access` defaults to `peer-open` and applies the
same rank inequalities to outgoing calls between sibling Runtime
Components. Compare call ranks independently of code layers. Every
call must satisfy its declared interface. Replies follow the
initiating call's contract. Declare event delivery in its interface.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import ComponentManifest, Property

class Property3138(Property):
    name = 'Boundaries'
    bearer = ComponentManifest
    field_options = {'default': None}
    property.value.format = dict[str, object] | None
```
