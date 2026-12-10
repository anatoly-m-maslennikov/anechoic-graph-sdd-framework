---
Atom Family: SPEC
Atom ID: AN-S-5746
Concern:
  Subject: TOML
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

TOML Model Manifest

## Meaning

A TOML File carries TOML content.

## Formal Manifest

```lean
def toml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TOML"⟩
  properties := []
  authority := "SSOT"

def toml_file_parent : ModelRelationFact :=
  ⟨toml_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
