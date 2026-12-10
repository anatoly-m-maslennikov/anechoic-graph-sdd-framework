---
atom_family: SPEC
atom_id: AN-S-4896
concern:
  subject: Viewpoint
  path: Model/Graph
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 7
  updated_at: "2026-11-28T15:16:37.698017+00:00"
---

## Summary

Declare Viewpoint

## Semantics

A Viewpoint groups Spec Atoms by the concern they address. Each Viewpoint has one
canonical Manifest with its meaning, axis presets, and sources. A narrower
Viewpoint specializes its parent's scope.

A Viewpoint can list canonical subviewpoints and links to Viewpoints already declared
elsewhere in the tree. A link exposes the target in another grouping.
Each alternative lists the subparts that make up one grouping.

IO groups interactions across the Project runtime boundary. Inbound
contains Public API, UI, and inbound DTA. UI contains UX and VIZ.
Outbound contains Consumed API and outbound DTA.

SWD contains Internal API, including IPC. Internal data transformation
rules belong to SWD/DBT.

Each Component selects the Viewpoint scopes for its own Spec Atoms. A Spec Atom
uses one authored Viewpoint path. Within a Component, expanded scopes can be
disjoint or nested. Partial overlap is invalid.

A fixed preset must hold. An authored value can override a default. Project
and Component Manifests select the Viewpoint paths they enable.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import SpecificationViewpoint

class Viewpoint:
    node.parts = {
        'SPEC': SpecificationViewpoint,
    }
```

## Sources

- [ISO/IEC/IEEE 42010:2022 — Architecture description](https://www.iso.org/standard/74393.html) covers architecture viewpoints and concerns.
