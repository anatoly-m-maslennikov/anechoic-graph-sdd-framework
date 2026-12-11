---
Atom Family: SPEC
Atom ID: AN-S-5526
Concern:
  Subject: File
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
  - AN-S-5526@1
  - AN-S-5526@2
  - AN-S-5526@3
State:
  Status: archived
  Version: 4
---

## Summary

File Manifest

## Meaning

A File is an addressable unit of content in a Filesystem.
A File can carry the content of an Atom revision.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5527
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def file_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/File", is_contained_by, "Carrier/Filesystem"⟩
```
