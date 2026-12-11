---
Atom Family: SPEC
Atom ID: AN-S-5528
Concern:
  Subject: Folder
  Path: Carrier/Filesystem
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5528@1
  - AN-S-5528@2
  - AN-S-5528@3
State:
  Status: archived
  Version: 4
---

## Summary

Folder Manifest

## Meaning

A Folder groups entries in a Filesystem.
It gives those entries a common path.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5527
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def folder_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/Folder", is_contained_by, "Carrier/Filesystem"⟩
```
