---
Atom Family: SPEC
Atom ID: AN-S-5672
Concern:
  Subject: Plain Text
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
  - AN-S-5672@1
  - AN-S-5672@2
  - AN-S-5672@3
State:
  Status: archived
  Version: 4
---

## Summary

Plain Text Model Manifest

## Meaning

A Plain Text File carries text without a structured format.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def plain_text_file : Node where
  ref := ⟨asset_file.ref.name ++ "//Plain Text"⟩
  properties := []
  authority := "SSOT"

def plain_text_file_parent : ModelRelationFact :=
  ⟨plain_text_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
