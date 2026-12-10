---
atom_family: SPEC
atom_id: AN-S-3133
concern:
  subject: Prefix
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 5
  updated_at: "2026-11-26T15:52:32.513891+00:00"
---

## Summary

Declare Prefix

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import ProjectManifest, Property

class Property3133(Property):
    name = 'Prefix'
    bearer = ProjectManifest
    property.cardinality = 1
    property.value.cardinality = 1
    property.value.format = str
```

## Semantics

Prefix identifies the Project namespace in its Atom IDs. Record the Operator’s uppercase Prefix in the Project Manifest before creating the first native Atom. Validate it as written.
