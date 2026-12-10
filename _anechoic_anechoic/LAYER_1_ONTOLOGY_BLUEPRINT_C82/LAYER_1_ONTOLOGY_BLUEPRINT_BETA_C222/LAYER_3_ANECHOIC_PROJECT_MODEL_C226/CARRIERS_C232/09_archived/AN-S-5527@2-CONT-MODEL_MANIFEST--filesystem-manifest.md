---
Atom Family: SPEC
Atom ID: AN-S-5527
Concern:
  Subject: Filesystem
  Path: Carrier
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5527@1
State:
  Status: archived
  Version: 2
---

## Summary

Filesystem Manifest

## Meaning

A Filesystem organizes Files and Folders at named paths.
It provides path-based storage for Carriers.

## Formal Manifest

```lean
def filesystem_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem", is_contained_by, "Carrier"⟩
```
