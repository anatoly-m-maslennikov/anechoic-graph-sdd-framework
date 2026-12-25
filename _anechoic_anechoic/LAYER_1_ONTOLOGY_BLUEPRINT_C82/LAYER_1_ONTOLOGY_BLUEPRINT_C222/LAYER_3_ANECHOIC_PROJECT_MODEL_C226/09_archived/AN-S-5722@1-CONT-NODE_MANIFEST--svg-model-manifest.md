---
Atom Family: SPEC
Atom ID: AN-S-5722
Concern:
  Subject: SVG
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

SVG Model Manifest

## Meaning

An SVG File carries vector graphics.

## Formal Manifest

```lean
def svg_file : Node where
  ref := ⟨asset_file.ref.name ++ "//SVG"⟩
  properties := []
  authority := "SSOT"

def svg_file_parent : ModelRelationFact :=
  ⟨svg_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
