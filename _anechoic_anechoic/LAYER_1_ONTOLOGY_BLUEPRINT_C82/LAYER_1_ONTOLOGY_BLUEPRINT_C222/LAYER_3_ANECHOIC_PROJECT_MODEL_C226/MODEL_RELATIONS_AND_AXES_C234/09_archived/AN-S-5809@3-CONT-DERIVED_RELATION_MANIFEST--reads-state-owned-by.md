---
Atom Family: SPEC
Atom ID: AN-S-5809
Concern:
  Subject: reads_state_owned_by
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
  - AN-S-5809@1
  - AN-S-5809@2
State:
  Status: archived
  Version: 3
---

## Summary

reads_state_owned_by

## Meaning

Relate a reading Package to the Package that owns the resource.
Derive the edge from a resolved read of that resource.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def reads_state_owned_by : Relation where
  name := "reads_state_owned_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4872"

def reads_state_owned_by_parent : ModelRelationFact :=
  relation_model_parent reads_state_owned_by
```
