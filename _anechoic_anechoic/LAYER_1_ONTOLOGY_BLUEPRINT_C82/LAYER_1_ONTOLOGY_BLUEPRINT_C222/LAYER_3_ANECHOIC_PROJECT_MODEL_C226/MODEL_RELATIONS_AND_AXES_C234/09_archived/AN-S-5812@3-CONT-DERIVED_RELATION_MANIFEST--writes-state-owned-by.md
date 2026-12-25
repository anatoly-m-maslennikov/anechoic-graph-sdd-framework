---
Atom Family: SPEC
Atom ID: AN-S-5812
Concern:
  Subject: writes_state_owned_by
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5812@1
  - AN-S-5812@2
State:
  Status: archived
  Version: 3
---

## Summary

writes_state_owned_by

## Meaning

Relate a writing Package to the Package that owns the resource.
Derive the edge from a resolved write of that resource.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def writes_state_owned_by : Relation where
  name := "writes_state_owned_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4874"

def writes_state_owned_by_parent : ModelRelationFact :=
  relation_model_parent writes_state_owned_by
```
