---
Atom Family: SPEC
Atom ID: AN-S-5478
Concern:
  Subject: Atom Revision
  Path: Atom
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5478@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom Revision Manifest

## Meaning

An Atom Revision is one version of an Atom.
It uses the Atom’s Properties.

## Formal Manifest

```lean
def atom_revision : Node where
  ref := ⟨atom.ref.name ++ "//Atom Revision"⟩
  properties := []
  authority := "SSOT"

def atom_revision_parent : ModelRelationFact :=
  ⟨atom_revision.ref.name, is_narrower_than, atom.ref.name⟩
```
