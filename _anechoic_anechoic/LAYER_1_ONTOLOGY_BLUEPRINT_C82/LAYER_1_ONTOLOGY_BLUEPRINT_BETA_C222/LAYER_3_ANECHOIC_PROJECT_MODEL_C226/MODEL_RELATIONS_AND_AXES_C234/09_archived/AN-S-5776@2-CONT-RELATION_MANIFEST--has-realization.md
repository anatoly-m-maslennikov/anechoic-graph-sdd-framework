---
Atom Family: SPEC
Atom ID: AN-S-5776
Concern:
  Subject: HAS_REALIZATION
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
  - AN-S-5776@1
State:
  Status: archived
  Version: 2
---

## Summary

HAS_REALIZATION

## Meaning

Relate an Atom to a Package or Module that realizes it.
Use the binding declared in the Package's Spec Bind sidecar.

## Formal Manifest

```lean
def has_realization : Relation where
  name := "HAS_REALIZATION"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } }
  ]
  definition := .ssot

def has_realization_parent : ModelRelationFact :=
  relation_model_parent has_realization
```
