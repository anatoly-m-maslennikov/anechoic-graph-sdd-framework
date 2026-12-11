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
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5748@1
  - AN-S-5748@2
  - AN-S-5748@3
State:
  Status: archived
  Version: 4
---

## Summary

TSV Model Manifest

## Meaning

A TSV File carries tab-separated tabular data.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5434
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def tsv_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TSV"⟩
  properties := []
  authority := "SSOT"

def tsv_file_parent : ModelRelationFact :=
  ⟨tsv_file.ref.name, is_narrower_than, asset_file.ref.name⟩
```
