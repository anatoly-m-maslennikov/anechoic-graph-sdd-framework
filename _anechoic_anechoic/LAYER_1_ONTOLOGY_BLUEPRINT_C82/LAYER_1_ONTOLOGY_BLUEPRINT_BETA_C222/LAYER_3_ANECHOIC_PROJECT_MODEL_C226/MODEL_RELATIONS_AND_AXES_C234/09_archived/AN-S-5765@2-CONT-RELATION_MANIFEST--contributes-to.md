---
Atom Family: SPEC
Atom ID: AN-S-5765
Concern:
  Subject: CONTRIBUTES_TO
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
  - AN-S-5765@1
State:
  Status: archived
  Version: 2
---

## Summary

CONTRIBUTES_TO

## Meaning

Relate a Specification to the claim it supports.
Verification establishes whether that claim is satisfied.

## Formal Manifest

```lean
def contributes_to : Relation where
  name := "CONTRIBUTES_TO"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] } }
  ]
  definition := .ssot

def contributes_to_parent : ModelRelationFact :=
  relation_model_parent contributes_to
```
