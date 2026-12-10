---
Atom Family: SPEC
Atom ID: AN-S-5756
Concern:
  Subject: ZIP
  Path: Carrier/Filesystem/File//Asset File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5756@1
State:
  Status: archived
  Version: 2
---

## Summary

ZIP Model Manifest

## Meaning

A ZIP File carries a ZIP archive.

## Formal Manifest

```lean
def zip_file : Node where
  ref := ⟨asset_file.ref.name ++ "//ZIP"⟩
  properties := []
  authority := "SSOT"

def zip_file_parent : ModelRelationFact :=
  ⟨zip_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
