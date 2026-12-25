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
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5746@1
  - AN-S-5746@2
  - AN-S-5746@3
State:
  Status: archived
  Version: 4
---

## Summary

TOML Model Manifest

## Meaning

A TOML File carries TOML content.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def toml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TOML"⟩
  properties := []
  authority := "SSOT"

def toml_file_parent : ModelRelationFact :=
  ⟨toml_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
