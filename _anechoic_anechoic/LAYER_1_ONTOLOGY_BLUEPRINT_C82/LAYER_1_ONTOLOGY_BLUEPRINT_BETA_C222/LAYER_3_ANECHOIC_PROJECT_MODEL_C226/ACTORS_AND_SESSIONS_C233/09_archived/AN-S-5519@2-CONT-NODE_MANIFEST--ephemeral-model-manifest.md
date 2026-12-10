---
Atom Family: SPEC
Atom ID: AN-S-5519
Concern:
  Subject: Ephemeral
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5519@1
State:
  Status: archived
  Version: 2
---

## Summary

Ephemeral Model Manifest

## Meaning

An Ephemeral Node represents state held for ongoing work.

## Formal Manifest

```lean
def ephemeral : Node where
  ref := ⟨node_parent.source ++ "//Ephemeral"⟩
  properties := []
  authority := "SSOT"

def ephemeral_parent : ModelRelationFact :=
  ⟨ephemeral.ref.name, is_narrower_than, node_parent.source⟩
```
