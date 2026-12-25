---
Atom Family: SPEC
Atom ID: AN-S-5525
Concern:
  Subject: Executable File
  Path: Carrier/Filesystem/File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5525@1
State:
  Status: archived
  Version: 2
---

## Summary

Executable File Model Manifest

## Meaning

An Executable File carries executable code.

## Formal Manifest

```lean
def executable_file : Node where
  ref := ⟨file_parent.source ++ "//Executable File"⟩
  properties := []
  authority := "SSOT"

def executable_file_parent : ModelRelationFact :=
  ⟨executable_file.ref.name, is_narrower_than, file_parent.source⟩
```
