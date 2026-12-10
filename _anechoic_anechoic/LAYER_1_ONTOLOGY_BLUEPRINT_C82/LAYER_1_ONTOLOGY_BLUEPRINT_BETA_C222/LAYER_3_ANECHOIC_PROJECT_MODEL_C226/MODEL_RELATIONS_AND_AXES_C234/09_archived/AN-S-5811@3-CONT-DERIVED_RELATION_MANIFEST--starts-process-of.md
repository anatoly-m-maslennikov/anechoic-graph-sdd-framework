---
Atom Family: SPEC
Atom ID: AN-S-5811
Concern:
  Subject: starts_process_of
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
  - AN-S-5811@1
  - AN-S-5811@2
State:
  Status: archived
  Version: 3
---

## Summary

starts_process_of

## Meaning

Relate a launching Package to the Package that owns the entry point.
Derive the edge from a resolved launch site.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def starts_process_of : Relation where
  name := "starts_process_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4870"

def starts_process_of_parent : ModelRelationFact :=
  relation_model_parent starts_process_of
```
