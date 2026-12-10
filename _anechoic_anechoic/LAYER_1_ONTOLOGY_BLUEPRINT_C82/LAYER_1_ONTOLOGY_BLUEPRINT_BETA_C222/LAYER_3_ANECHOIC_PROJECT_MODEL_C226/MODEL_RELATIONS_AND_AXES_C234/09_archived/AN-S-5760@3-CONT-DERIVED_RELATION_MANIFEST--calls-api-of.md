---
Atom Family: SPEC
Atom ID: AN-S-5760
Concern:
  Subject: calls_api_of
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
  - AN-S-5760@1
  - AN-S-5760@2
State:
  Status: archived
  Version: 3
---

## Summary

calls_api_of

## Meaning

Relate a calling Package to the Package that owns the called operation.
Derive the edge from a resolved call.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def calls_api_of : Relation where
  name := "calls_api_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4868"

def calls_api_of_parent : ModelRelationFact :=
  relation_model_parent calls_api_of
```
