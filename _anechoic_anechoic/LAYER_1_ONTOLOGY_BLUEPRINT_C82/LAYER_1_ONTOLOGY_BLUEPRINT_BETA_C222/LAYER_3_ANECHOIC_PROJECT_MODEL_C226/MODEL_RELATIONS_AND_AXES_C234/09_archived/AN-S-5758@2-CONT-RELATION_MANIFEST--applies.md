---
Atom Family: SPEC
Atom ID: AN-S-5758
Concern:
  Subject: APPLIES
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
  - AN-S-5758@1
State:
  Status: archived
  Version: 2
---

## Summary

APPLIES

## Meaning

Relate an Applicable Principle to the Axiom it applies.
Both endpoints are declared Specification types.

## Formal Manifest

```lean
def applies : Relation where
  name := "APPLIES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] } }
  ]
  definition := .ssot

def applies_parent : ModelRelationFact :=
  relation_model_parent applies
```
