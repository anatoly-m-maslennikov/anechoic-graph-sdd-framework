---
Atom Family: SPEC
Atom ID: AN-S-5748
Concern:
  Subject: TSV
  Path: Carrier/Filesystem/File//Asset File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

TSV Model Manifest

## Meaning

A TSV File carries tab-separated tabular data.

## Formal Manifest

```lean
def tsv_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TSV"⟩
  properties := []
  authority := "SSOT"

def tsv_file_parent : ModelRelationFact :=
  ⟨tsv_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
