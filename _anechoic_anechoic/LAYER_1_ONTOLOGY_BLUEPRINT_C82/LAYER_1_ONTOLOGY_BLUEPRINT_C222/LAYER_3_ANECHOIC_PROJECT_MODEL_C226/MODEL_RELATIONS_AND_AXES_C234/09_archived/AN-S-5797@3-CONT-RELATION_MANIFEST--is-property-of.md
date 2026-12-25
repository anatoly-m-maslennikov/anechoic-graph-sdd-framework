---
Atom Family: SPEC
Atom ID: AN-S-5797
Concern:
  Subject: IS_PROPERTY_OF
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5797@1
  - AN-S-5797@2
State:
  Status: archived
  Version: 3
---

## Summary

IS_PROPERTY_OF

## Meaning

Bind an owned Property to one Node or Property.
Declare a global Property at Model scope.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_property_of : Relation where
  name := "IS_PROPERTY_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Node", "Property"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, other_count := some ⟨0, some 1⟩ }
  ]
  short_notations := [⟨.canonical, ".", .target_then_source⟩]

def is_property_of_parent : ModelRelationFact :=
  relation_model_parent is_property_of
```
