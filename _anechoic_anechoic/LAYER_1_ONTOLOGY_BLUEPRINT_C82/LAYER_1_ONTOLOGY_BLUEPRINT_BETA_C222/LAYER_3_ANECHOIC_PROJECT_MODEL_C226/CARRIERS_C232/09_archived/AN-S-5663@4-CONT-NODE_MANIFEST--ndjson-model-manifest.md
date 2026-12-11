---
Atom Family: SPEC
Atom ID: AN-S-5663
Concern:
  Subject: NDJSON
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
  - AN-S-5663@1
  - AN-S-5663@2
  - AN-S-5663@3
State:
  Status: archived
  Version: 4
---

## Summary

NDJSON Model Manifest

## Meaning

An NDJSON File carries one JSON value per line.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def ndjson_file : Node where
  ref := ⟨asset_file.ref.name ++ "//NDJSON"⟩
  properties := []
  authority := "SSOT"

def ndjson_file_parent : ModelRelationFact :=
  ⟨ndjson_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
