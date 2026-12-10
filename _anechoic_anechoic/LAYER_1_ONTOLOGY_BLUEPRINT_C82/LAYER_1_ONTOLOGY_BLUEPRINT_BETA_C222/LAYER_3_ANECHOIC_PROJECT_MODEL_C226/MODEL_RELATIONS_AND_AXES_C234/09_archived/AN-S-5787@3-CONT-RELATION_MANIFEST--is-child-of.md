---
Atom Family: SPEC
Atom ID: AN-S-5787
Concern:
  Subject: IS_CHILD_OF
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
  - AN-S-5787@1
  - AN-S-5787@2
State:
  Status: archived
  Version: 3
---

## Summary

IS_CHILD_OF

## Meaning

Relate an Atom, Component or Package instance to a parent in its own family. The parent has the same type or a broader type on its narrowing branch.
A top-level Component has no parent. A Package can also have a Component container.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_child_of : Relation where
  name := "IS_CHILD_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Atom"] }
      target := { level := .instances, allowed_types := ["Atom"] } },
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ },
    { side := .source, applies_to := some "Component", other_count := some ⟨0, some 1⟩ }
  ]

def is_child_of_parent : ModelRelationFact :=
  relation_model_parent is_child_of
```
