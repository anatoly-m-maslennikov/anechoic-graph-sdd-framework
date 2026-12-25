---
Atom Family: SPEC
Atom ID: AN-S-5789
Concern:
  Subject: IS_CONTAINED_BY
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
  - AN-S-5789@1
  - AN-S-5789@2
State:
  Status: archived
  Version: 3
---

## Summary

IS_CONTAINED_BY

## Meaning

Relate an Atom or Package instance to its direct Component container on a different Model branch.
A Model Manifest can place a declaration under any direct Model parent.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_contained_by : Relation where
  name := "IS_CONTAINED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Atom"] }
      target := { level := .instances, allowed_types := ["Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Component"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ }
  ]

def is_contained_by_parent : ModelRelationFact :=
  relation_model_parent is_contained_by
```
