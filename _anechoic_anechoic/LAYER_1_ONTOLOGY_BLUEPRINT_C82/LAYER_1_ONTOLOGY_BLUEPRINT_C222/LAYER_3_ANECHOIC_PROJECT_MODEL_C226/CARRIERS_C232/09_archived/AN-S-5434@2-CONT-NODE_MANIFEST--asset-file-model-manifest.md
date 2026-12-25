---
Atom Family: SPEC
Atom ID: AN-S-5434
Concern:
  Subject: Asset File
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
  - AN-S-5434@1
State:
  Status: archived
  Version: 2
---

## Summary

Asset File Model Manifest

## Meaning

An Asset File carries non-executable content. Its encoding can be text or binary data.

## Formal Manifest

```lean
def asset_file : Node where
  ref := ⟨file_parent.source ++ "//Asset File"⟩
  properties := []
  authority := "SSOT"

def asset_file_parent : ModelRelationFact :=
  ⟨asset_file.ref.name, is_narrower_than, file_parent.source⟩
```
