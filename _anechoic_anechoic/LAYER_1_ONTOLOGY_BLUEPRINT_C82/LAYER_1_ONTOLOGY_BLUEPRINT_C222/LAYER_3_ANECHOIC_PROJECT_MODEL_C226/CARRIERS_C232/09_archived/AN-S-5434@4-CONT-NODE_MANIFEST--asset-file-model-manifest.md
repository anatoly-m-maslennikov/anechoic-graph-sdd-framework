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
  - AN-S-5434@2
  - AN-S-5434@3
State:
  Status: archived
  Version: 4
---

## Summary

Asset File Model Manifest

## Meaning

An Asset File carries non-executable content. Its encoding can be text or binary data.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5526
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def asset_file : Node where
  ref := ⟨file_parent.source ++ "//Asset File"⟩
  properties := []
  authority := "SSOT"

def asset_file_parent : ModelRelationFact :=
  ⟨asset_file.ref.name, is_narrower_than, file_parent.source⟩
```
