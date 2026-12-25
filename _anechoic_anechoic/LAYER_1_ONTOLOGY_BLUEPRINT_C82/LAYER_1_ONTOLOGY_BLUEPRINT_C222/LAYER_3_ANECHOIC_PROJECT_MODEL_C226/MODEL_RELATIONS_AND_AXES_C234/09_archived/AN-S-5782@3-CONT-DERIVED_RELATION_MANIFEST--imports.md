---
Atom Family: SPEC
Atom ID: AN-S-5782
Concern:
  Subject: imports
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
  - AN-S-5782@1
  - AN-S-5782@2
State:
  Status: archived
  Version: 3
---

## Summary

imports

## Meaning

Relate the importing Package to the Package it imports.
Derive the edge from a resolved import occurrence.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def imports : Relation where
  name := "imports"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4861"

def imports_parent : ModelRelationFact :=
  relation_model_parent imports
```
