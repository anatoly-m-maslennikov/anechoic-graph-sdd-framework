---
Atom Family: SPEC
Atom ID: AN-S-5754
Concern:
  Subject: XML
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
  - AN-S-5754@1
State:
  Status: archived
  Version: 2
---

## Summary

XML Model Manifest

## Meaning

An XML File carries XML data.

## Formal Manifest

```lean
def xml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//XML"⟩
  properties := []
  authority := "SSOT"

def xml_file_parent : ModelRelationFact :=
  ⟨xml_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
