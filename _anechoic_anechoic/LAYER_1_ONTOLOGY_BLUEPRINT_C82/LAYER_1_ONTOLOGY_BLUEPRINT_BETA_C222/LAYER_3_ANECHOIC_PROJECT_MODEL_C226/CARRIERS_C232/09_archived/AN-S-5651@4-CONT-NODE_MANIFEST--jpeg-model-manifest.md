---
Atom Family: SPEC
Atom ID: AN-S-5651
Concern:
  Subject: JPEG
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
  - AN-S-5651@1
  - AN-S-5651@2
  - AN-S-5651@3
State:
  Status: archived
  Version: 4
---

## Summary

JPEG Model Manifest

## Meaning

A JPEG File carries a raster image.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def jpeg_file : Node where
  ref := ⟨asset_file.ref.name ++ "//JPEG"⟩
  properties := []
  authority := "SSOT"

def jpeg_file_parent : ModelRelationFact :=
  ⟨jpeg_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
