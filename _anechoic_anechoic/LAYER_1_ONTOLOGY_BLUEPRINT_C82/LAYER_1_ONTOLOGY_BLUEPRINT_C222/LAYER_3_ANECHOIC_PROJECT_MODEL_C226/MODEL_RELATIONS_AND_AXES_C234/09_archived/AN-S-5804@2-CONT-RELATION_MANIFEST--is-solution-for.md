---
Atom Family: SPEC
Atom ID: AN-S-5804
Concern:
  Subject: IS_SOLUTION_FOR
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
  - AN-S-5804@1
State:
  Status: archived
  Version: 2
---

## Summary

IS_SOLUTION_FOR

## Meaning

Relate an Atom to the Contract whose guarantee it implements.
The target identifies the guarantee the source addresses.

## Formal Manifest

```lean
def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot

def is_solution_for_parent : ModelRelationFact :=
  relation_model_parent is_solution_for
```
