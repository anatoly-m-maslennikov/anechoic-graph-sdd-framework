---
Atom Family: SPEC
Atom ID: AN-S-5473
Concern:
  Subject: Atom
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5473@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom Manifest

## Meaning

Header and Content are the two authored root Properties. Derived holds computed values.
The Atom takes its identity from Header.Atom ID.

## Formal Manifest

```lean
def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content", "Derived"]
  authority := "SSOT"

def atom_parent : ModelRelationFact :=
  ⟨atom.ref.name, is_narrower_than, node_parent.source⟩

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Atom ID"]⟩
```
