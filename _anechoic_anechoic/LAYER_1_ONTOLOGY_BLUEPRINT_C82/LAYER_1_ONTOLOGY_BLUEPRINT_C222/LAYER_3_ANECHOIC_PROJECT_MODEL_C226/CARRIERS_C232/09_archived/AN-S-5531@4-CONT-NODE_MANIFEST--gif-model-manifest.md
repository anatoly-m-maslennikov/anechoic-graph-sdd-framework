---
Atom Family: SPEC
Atom ID: AN-S-5531
Concern:
  Subject: GIF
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
  - AN-S-5531@1
  - AN-S-5531@2
  - AN-S-5531@3
State:
  Status: archived
  Version: 4
---

## Summary

GIF Model Manifest

## Meaning

A GIF File carries a raster image or animation.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def gif_file : Node where
  ref := ⟨asset_file.ref.name ++ "//GIF"⟩
  properties := []
  authority := "SSOT"

def gif_file_parent : ModelRelationFact :=
  ⟨gif_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
