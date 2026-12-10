---
Atom Family: SPEC
Atom ID: AN-S-5801
Concern:
  Subject: IS_REPLACEMENT_FOR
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
  - AN-S-5801@1
State:
  Status: archived
  Version: 2
---

## Summary

IS_REPLACEMENT_FOR

## Meaning

Relate a successor Atom to one of the predecessors it supersedes.
A replacement Draft identifies the exact predecessor revision.

## Formal Manifest

```lean
def is_replacement_for : Relation where
  name := "IS_REPLACEMENT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], reference_form := some "exact_atom_revision" } }
  ]
  definition := .ssot
  forbidden_status_pairs := [("active", "active")]

def is_replacement_for_parent : ModelRelationFact :=
  relation_model_parent is_replacement_for
```
